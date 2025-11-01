#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复缩进并实现完美字幕生成
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 新方法的完整代码（正确缩进）
NEW_METHOD = '''    def _build_srt_from_final_segments(self, audio_segments: List[Dict[str, Any]], target_srt_path: str) -> bool:
        """
        完美的字幕生成：直接基于音频片段的实际时长
        
        原则：
        1. 直接使用 audio_segments 中的实际时长
        2. 不依赖静音检测
        3. 不进行多次调整
        4. 使用累积cursor避免误差
        
        规则：
        - TTS片段：生成字幕条目
        - TTS后紧跟间隔音且间隔音后是背景音：字幕包含间隔音（延长）
        - 背景音后紧跟间隔音且间隔音后是TTS：字幕从间隔音开始（提前）
        - 背景音：不生成字幕
        """
        try:
            if not audio_segments:
                config.logger.error("[SUBTITLE] 空的片段列表，无法重建SRT")
                return False
            
            config.logger.info(f"[SUBTITLE-PERFECT] 开始生成完美对齐的字幕，共{len(audio_segments)}个片段")
            
            timeline = []
            cursor = 0  # 当前时间位置（累积）
            
            i = 0
            while i < len(audio_segments):
                seg = audio_segments[i]
                seg_type = seg.get('segment_type', '')
                seg_duration = int(max(1, seg.get('duration_ms', 1)))
                seg_text = seg.get('text', '')
                
                config.logger.debug(f"[SUBTITLE-PERFECT] 片段{i}: 类型={seg_type}, 时长={seg_duration}ms, cursor={cursor}ms")
                
                if seg_type in ['tts_audio', 'tts_processed']:
                    # TTS片段：生成字幕
                    start = cursor
                    duration = seg_duration
                    
                    # 检查后面是否有间隔音需要包含
                    if i + 1 < len(audio_segments):
                        next_seg = audio_segments[i + 1]
                        next_type = next_seg.get('segment_type', '')
                        
                        if next_type == 'interval_audio':
                            # 后面是间隔音，检查间隔音后面是什么
                            if i + 2 < len(audio_segments):
                                after_interval = audio_segments[i + 2]
                                after_type = after_interval.get('segment_type', '')
                                
                                if after_type == 'background_audio':
                                    # TTS -> 间隔音 -> 背景音：包含间隔音
                                    interval_duration = int(max(1, next_seg.get('duration_ms', 1)))
                                    duration += interval_duration
                                    config.logger.info(f"[SUBTITLE-PERFECT] 条目{len(timeline)+1}: 包含后续间隔音{interval_duration}ms")
                                    i += 1  # 跳过间隔音
                            else:
                                # 间隔音是最后一个，包含它
                                interval_duration = int(max(1, next_seg.get('duration_ms', 1)))
                                duration += interval_duration
                                config.logger.info(f"[SUBTITLE-PERFECT] 条目{len(timeline)+1}: 包含最后的间隔音{interval_duration}ms")
                                i += 1
                    
                    end = start + duration
                    
                    if seg_text:
                        timeline.append({
                            'start': start,
                            'end': end,
                            'text': seg_text
                        })
                        config.logger.info(f"[SUBTITLE-PERFECT] 生成条目{len(timeline)}: {start}ms - {end}ms (时长{duration}ms)")
                    
                    cursor = end
                    i += 1
                    
                elif seg_type == 'interval_audio':
                    # 独立的间隔音（前面不是TTS）
                    # 检查后面是否是TTS
                    if i + 1 < len(audio_segments):
                        next_seg = audio_segments[i + 1]
                        next_type = next_seg.get('segment_type', '')
                        
                        if next_type in ['tts_audio', 'tts_processed']:
                            # 间隔音 -> TTS：不移动cursor，让TTS从这里开始
                            config.logger.info(f"[SUBTITLE-PERFECT] 间隔音{i}将被下一个TTS包含")
                            # 不移动cursor
                        else:
                            # 间隔音 -> 其他：移动cursor
                            cursor += seg_duration
                    else:
                        # 最后一个间隔音：移动cursor
                        cursor += seg_duration
                    
                    i += 1
                    
                elif seg_type == 'background_audio':
                    # 背景音：不生成字幕，移动cursor
                    config.logger.info(f"[SUBTITLE-PERFECT] 背景音片段{i}: {cursor}ms - {cursor + seg_duration}ms")
                    cursor += seg_duration
                    i += 1
                    
                else:
                    # 其他类型：移动cursor
                    cursor += seg_duration
                    i += 1
            
            # 生成SRT文件
            def ms_to_srt(ms: int) -> str:
                ms = max(0, int(ms))
                h = ms // 3600000
                ms %= 3600000
                m = ms // 60000
                ms %= 60000
                s = ms // 1000
                ms = ms % 1000
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
            
            lines = []
            for idx, it in enumerate(timeline, start=1):
                start_str = ms_to_srt(it['start'])
                end_str = ms_to_srt(it['end'])
                text = it['text'] if it['text'] is not None else ''
                
                lines.append(f"{idx}")
                lines.append(f"{start_str} --> {end_str}")
                lines.append(text)
                lines.append("")
            
            Path(target_srt_path).parent.mkdir(parents=True, exist_ok=True)
            with open(target_srt_path, 'w', encoding='utf-8') as f:
                f.write('\\n'.join(lines).strip())
            
            config.logger.info(f"[SUBTITLE-PERFECT] 生成完成: {len(timeline)}个字幕条目，总时长{cursor}ms")
            return True
            
        except Exception as e:
            config.logger.error(f"[SUBTITLE] 重建SRT失败: {str(e)}")
            return False

'''

def main():
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"❌ 找不到文件: {rate_file}")
        return False
    
    print("读取文件...")
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找方法位置
    method_start = content.find("def _build_srt_from_final_segments")
    if method_start < 0:
        print("❌ 找不到方法")
        return False
    
    # 查找方法结束位置（下一个同级方法）
    method_end = content.find("\n    def ", method_start + 1)
    if method_end < 0:
        method_end = len(content)
    
    print(f"找到方法位置: {method_start} - {method_end}")
    
    # 替换方法
    new_content = content[:method_start] + NEW_METHOD + content[method_end:]
    
    # 保存
    print("保存文件...")
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ 完成！")
    
    # 验证语法
    print("验证语法...")
    import py_compile
    try:
        py_compile.compile(str(rate_file), doraise=True)
        print("✅ 语法正确！")
        return True
    except SyntaxError as e:
        print(f"❌ 语法错误: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
