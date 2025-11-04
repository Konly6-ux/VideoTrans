#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加时间轴计算函数
"""

from pathlib import Path

def add_timeline_function():
    """在_merge_all_segments之前添加_calculate_absolute_timeline函数"""
    
    rate_file = Path("videotrans/task/_rate.py")
    content = rate_file.read_text(encoding='utf-8')
    
    # 查找第一个_merge_all_segments函数
    search_str = "    def _merge_all_segments(self, audio_segments: List[Dict[str, Any]], video_segments: List[Dict[str, Any]]) -> bool:"
    
    pos = content.find(search_str)
    
    if pos == -1:
        print("❌ 未找到_merge_all_segments函数")
        return False
    
    # 检查是否已经添加过
    if "_calculate_absolute_timeline" in content:
        print("⚠️  _calculate_absolute_timeline函数已存在")
        return True
    
    # 准备要插入的函数
    new_function = '''    def _calculate_absolute_timeline(self, audio_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        计算绝对时间轴 - 核心函数！
        
        根据每个音频片段的实际时长（actual_duration_ms）累加计算绝对时间。
        这是字幕与音频完美对齐的关键！
        
        Args:
            audio_segments: 音频片段列表（每个片段包含actual_duration_ms）
            
        Returns:
            更新后的音频片段列表（每个片段包含start_ms和end_ms）
        """
        try:
            config.logger.info("[TIMELINE] ========================================")
            config.logger.info("[TIMELINE] 开始计算绝对时间轴（基于实际音频时长）")
            config.logger.info("[TIMELINE] ========================================")
            
            cumulative_time_ms = 0
            tts_count = 0
            interval_count = 0
            background_count = 0
            
            for i, segment in enumerate(audio_segments):
                # 获取实际时长
                actual_duration_ms = segment.get('actual_duration_ms', 0)
                
                if actual_duration_ms == 0:
                    config.logger.warning(f"[TIMELINE] 警告：片段{i+1}的实际时长为0")
                    continue
                
                # 计算绝对时间
                segment['start_ms'] = cumulative_time_ms
                segment['end_ms'] = cumulative_time_ms + actual_duration_ms
                
                # 累加时间
                cumulative_time_ms += actual_duration_ms
                
                # 日志和统计
                segment_type = segment.get('segment_type', 'unknown')
                
                if segment_type == 'tts_audio':
                    tts_count += 1
                    text = segment.get('text', '')[:30]
                    config.logger.info(f"[TIMELINE] TTS片段{tts_count}: {segment['start_ms']}ms - {segment['end_ms']}ms ({actual_duration_ms}ms) | {text}...")
                
                elif segment_type == 'interval_audio':
                    interval_count += 1
                    config.logger.debug(f"[TIMELINE] 间隔音{interval_count}: {segment['start_ms']}ms - {segment['end_ms']}ms ({actual_duration_ms}ms)")
                
                elif segment_type == 'background_audio':
                    background_count += 1
                    config.logger.debug(f"[TIMELINE] 背景音{background_count}: {segment['start_ms']}ms - {segment['end_ms']}ms ({actual_duration_ms}ms)")
            
            config.logger.info("[TIMELINE] ========================================")
            config.logger.info(f"[TIMELINE] 时间轴计算完成！")
            config.logger.info(f"[TIMELINE] 总时长: {cumulative_time_ms}ms ({cumulative_time_ms/1000:.2f}秒)")
            config.logger.info(f"[TIMELINE] TTS片段: {tts_count}个")
            config.logger.info(f"[TIMELINE] 间隔音: {interval_count}个")
            config.logger.info(f"[TIMELINE] 背景音: {background_count}个")
            config.logger.info("[TIMELINE] ========================================")
            
            return audio_segments
            
        except Exception as e:
            config.logger.error(f"[ERROR] 时间轴计算失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())
            return audio_segments

'''
    
    # 在_merge_all_segments之前插入
    new_content = content[:pos] + new_function + "\n" + content[pos:]
    
    rate_file.write_text(new_content, encoding='utf-8')
    print("✅ 已添加_calculate_absolute_timeline函数")
    return True

if __name__ == "__main__":
    try:
        if add_timeline_function():
            print("\n修复完成！")
        else:
            print("\n修复失败")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
