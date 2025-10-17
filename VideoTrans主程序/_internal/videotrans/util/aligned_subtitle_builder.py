#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
from typing import List, Dict

from videotrans.configure import config
from videotrans.util import tools


def _ms_to_srt_time(ms: int) -> str:
    """将毫秒转换为SRT时间格式"""
    ms = max(0, int(ms))
    hours = ms // 3600000
    ms %= 3600000
    minutes = ms // 60000
    ms %= 60000
    seconds = ms // 1000
    milliseconds = ms % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


def _detect_leading_trailing_silence_ms(seg_path: str, silence_threshold_db: float = -40.0, chunk_ms: int = 10) -> Dict[str, int]:
    """使用 pydub 检测片段起止静音（毫秒）。失败时返回0。"""
    try:
        from pydub import AudioSegment
        from pydub.silence import detect_leading_silence
        audio = AudioSegment.from_file(seg_path)
        leading = detect_leading_silence(audio, silence_threshold=silence_threshold_db, chunk_size=chunk_ms)
        trailing = detect_leading_silence(audio.reverse(), silence_threshold=silence_threshold_db, chunk_size=chunk_ms)
        duration = len(audio)
        # 保护：避免过度修剪
        max_trim = max(0, duration - 60)  # 至少保留60ms，避免0长度
        leading = min(leading, max_trim)
        trailing = min(trailing, max_trim - leading)
        return {"leading_ms": int(leading), "trailing_ms": int(trailing), "duration_ms": int(duration)}
    except Exception as e:
        config.logger.warning(f"[SUBTITLE] 静音检测失败，跳过微调: {seg_path} ({e})")
        return {"leading_ms": 0, "trailing_ms": 0, "duration_ms": int(tools.get_audio_time(seg_path) * 1000)}


def build_srt_from_tts(queue_tts: List[Dict], output_srt: str, enable_energy_calibration: bool = True) -> bool:
    """
    [FIX] 完全重写版：根据调速后的音频片段生成完美对齐的字幕
    
    关键修复：
    1. 只对TTS音频片段生成字幕，跳过间隔音和背景音
    2. 使用正确的累计时间轴计算
    3. 确保字幕时间轴连续且不重叠
    4. 第一句话使用原字幕起始时间，其他使用累计时间
    """
    try:
        if not queue_tts or len(queue_tts) < 1:
            config.logger.warning("[SUBTITLE] TTS队列为空，跳过对齐字幕生成")
            return False

        config.logger.info(f"[SUBTITLE] 开始生成完美对齐字幕...")
        config.logger.info(f"   TTS队列长度: {len(queue_tts)}")

        # 按开始时间排序，保证与最终音轨拼接顺序一致
        sorted_items = []
        for it in queue_tts:
            if not it.get('filename') or not tools.vail_file(it['filename']):
                config.logger.warning(f"[SUBTITLE] 片段缺失，跳过: {it.get('filename')}")
                continue
            sorted_items.append(it)
        
        if not sorted_items:
            config.logger.warning("[SUBTITLE] 找不到任何可用的TTS分段，跳过对齐字幕生成")
            return False
        
        sorted_items.sort(key=lambda x: x.get('start_time', 0))
        config.logger.info(f"   有效TTS片段数: {len(sorted_items)}")

        # [FIX] 关键修复：只对TTS音频片段生成字幕，生成连续的字幕
        srt_lines = []
        current_time_ms = 0
        subtitle_index = 1
        tts_segment_count = 0  # TTS音频片段计数器
        
        # 获取原字幕第一句话的起始时间
        first_subtitle_start_ms = 0
        if sorted_items:
            first_subtitle_start_ms = sorted_items[0].get('start_time', 0) * 1000
            config.logger.info(f"[SUBTITLE] 原字幕第一句话起始时间: {_ms_to_srt_time(first_subtitle_start_ms)}")
        
        # 遍历所有TTS片段，生成连续的字幕
        for i, tts_item in enumerate(sorted_items):
            seg_path = tts_item['filename']
            
            # 获取音频文件的实际时长
            base_duration_ms = int(tools.get_audio_time(seg_path) * 1000)
            
            # [FIX] 关键修复：正确的时间轴计算
            if tts_segment_count == 0:
                # 第一句话：使用原字幕的起始时间
                start_time_ms = first_subtitle_start_ms
                end_time_ms = first_subtitle_start_ms + base_duration_ms
                config.logger.info(f"[FIX] 第一句话使用原字幕起始时间: {_ms_to_srt_time(start_time_ms)}")
            else:
                # 其他句子：使用累计时间轴
                start_time_ms = current_time_ms
                end_time_ms = current_time_ms + base_duration_ms
            
            # 获取字幕文本
            text = (tts_item.get('text') or '').strip()
            if text:
                # 生成字幕条目
                srt_lines.append(f"{subtitle_index}")
                srt_lines.append(f"{_ms_to_srt_time(start_time_ms)} --> {_ms_to_srt_time(end_time_ms)}")
                srt_lines.append(text)
                srt_lines.append("")
                
                config.logger.debug(f"[SUBTITLE] TTS片段{i+1}: {_ms_to_srt_time(start_time_ms)} --> {_ms_to_srt_time(end_time_ms)} ({base_duration_ms}ms)")
                subtitle_index += 1
                tts_segment_count += 1
                
                # [FIX] 关键修复：更新累计时间轴
                current_time_ms = end_time_ms
            else:
                config.logger.warning(f"[WARN] TTS片段{i+1}没有文本内容，跳过字幕生成")
                # 即使没有文本，也要记录时间轴
                current_time_ms += base_duration_ms

        if subtitle_index == 1:
            config.logger.warning("[SUBTITLE] 无有效文本，未生成字幕")
            return False

        # 写入对齐字幕文件
        Path(output_srt).parent.mkdir(parents=True, exist_ok=True)
        with open(output_srt, 'w', encoding='utf-8') as f:
            f.write('\n'.join(srt_lines))
        
        config.logger.info(f"[OK] 完美对齐字幕生成成功: {output_srt}")
        config.logger.info(f"   生成字幕条目数: {subtitle_index - 1}")
        config.logger.info(f"   TTS片段数: {tts_segment_count}")
        config.logger.info(f"   总时长: {current_time_ms}ms ({current_time_ms/1000:.2f}s)")
        
        return True
        
    except Exception as e:
        config.logger.exception(f"[ERROR] 生成对齐字幕失败: {e}", exc_info=True)
        return False 