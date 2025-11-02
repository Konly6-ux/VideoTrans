#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
回滚第一句话对齐功能
暂时移除第一句话对齐逻辑，保留200ms延迟功能
"""

def rollback():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("回滚第一句话对齐功能")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. 修改方法签名，移除first_subtitle_start_ms参数
    content = content.replace(
        'def _build_srt_from_final_segments(self, audio_segments: List[Dict[str, Any]], target_srt_path: str, first_subtitle_start_ms: int = None) -> bool:',
        'def _build_srt_from_final_segments(self, audio_segments: List[Dict[str, Any]], target_srt_path: str) -> bool:'
    )
    
    # 2. 移除_build_aligned_srts中读取第一句话时间的代码
    old_code1 = '''            # [CRITICAL] 读取源字幕第一句话的开始时间
            first_subtitle_start_ms = None
            try:
                if source_srt_path and Path(source_srt_path).exists():
                    content = Path(source_srt_path).read_text(encoding='utf-8', errors='ignore')
                    blocks = [b for b in content.split('\n\n') if b.strip()]
                    if blocks:
                        first_block = blocks[0]
                        lines = first_block.strip().split('\n')
                        if len(lines) >= 2 and ' --> ' in lines[1]:
                            start_str = lines[1].split(' --> ')[0].strip()
                            first_subtitle_start_ms = self._srt_time_to_ms(start_str)
                            config.logger.info(f"[FIRST-SUBTITLE] 源字幕第一句开始时间: {first_subtitle_start_ms}ms ({start_str})")
            except Exception as e:
                config.logger.warning(f"[FIRST-SUBTITLE] 无法读取源字幕第一句时间: {e}")
            
            # 目标语种（传入第一句话的时间）
            ok_target = self._build_srt_from_final_segments(audio_segments, target_srt_path, first_subtitle_start_ms)'''
    
    new_code1 = '''            # 目标语种
            ok_target = self._build_srt_from_final_segments(audio_segments, target_srt_path)'''
    
    content = content.replace(old_code1, new_code1)
    
    # 3. 移除first_subtitle_offset计算逻辑
    old_code2 = '''            # [CRITICAL] 计算第一句话需要的偏移量
            first_subtitle_offset = 0
            if first_subtitle_start_ms is not None and timeline:
                # 第一句话原本的开始时间（应用延迟后）
                first_original_start = timeline[0]['start']
                first_bg_count = timeline[0].get('background_count', 0)
                first_calculated_delay = BASE_DELAY_MS + (first_bg_count * PER_BACKGROUND_DELAY_MS)
                first_would_be_start = first_original_start + first_calculated_delay
                
                # 计算需要的偏移量，使第一句话对齐到源字幕时间
                first_subtitle_offset = first_subtitle_start_ms - first_would_be_start
                config.logger.info(f"[FIRST-SUBTITLE] 第一句话偏移量: {first_subtitle_offset}ms")
                config.logger.info(f"[FIRST-SUBTITLE] 原本会在 {first_would_be_start}ms，现在对齐到 {first_subtitle_start_ms}ms")
            
            lines = []
            for idx, it in enumerate(timeline, start=1):
                # 计算累积延迟：基础100ms + (背景音数量 × 200ms)
                bg_count = it.get('background_count', 0)
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # 开始和结束时间都增加累积延迟 + 第一句话偏移量
                delayed_start = it['start'] + total_delay + first_subtitle_offset
                delayed_end = it['end'] + total_delay + first_subtitle_offset'''
    
    new_code2 = '''            lines = []
            for idx, it in enumerate(timeline, start=1):
                # 计算累积延迟：基础100ms + (背景音数量 × 200ms)
                bg_count = it.get('background_count', 0)
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # 开始和结束时间都增加累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay'''
    
    content = content.replace(old_code2, new_code2)
    
    # 4. 简化日志输出
    old_log = '''                if idx == 1 and first_subtitle_offset != 0:
                    config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms + 对齐偏移{first_subtitle_offset}ms = 总延迟{total_delay + first_subtitle_offset}ms)")
                else:
                    config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms + 对齐偏移{first_subtitle_offset}ms = 总延迟{total_delay + first_subtitle_offset}ms)")'''
    
    new_log = '''                config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms = 总延迟{total_delay}ms)")'''
    
    content = content.replace(old_log, new_log)
    
    # 5. 修改文档字符串
    content = content.replace(
        '''        5. [NEW] 第一句话的开始时间与源字幕对齐
        
        规则:''',
        '''        
        规则:'''
    )
    
    content = content.replace(
        '''        Args:
            audio_segments: 音频片段列表
            target_srt_path: 目标字幕文件路径
            first_subtitle_start_ms: 源字幕第一句话的开始时间（毫秒），用于对齐
        """''',
        '''        """'''
    )
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n✅ 回滚完成！")
    print("\n已移除的功能：")
    print("  - 第一句话对齐逻辑")
    print("  - first_subtitle_start_ms参数")
    print("  - first_subtitle_offset计算")
    print("\n保留的功能：")
    print("  - 基础100ms延迟")
    print("  - 每个背景音额外200ms延迟")
    print("  - 背景音累积延迟逻辑")
    print("\n现在可以重新测试视频处理任务。")

if __name__ == "__main__":
    rollback()
