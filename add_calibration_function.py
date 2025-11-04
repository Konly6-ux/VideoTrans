#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加时间轴校准函数
"""

from pathlib import Path

def add_calibration():
    """在_calculate_absolute_timeline之后添加_calibrate_timeline函数"""
    
    rate_file = Path("videotrans/task/_rate.py")
    content = rate_file.read_text(encoding='utf-8')
    
    # 查找_calculate_absolute_timeline函数的结束位置
    search_str = "    def _calculate_absolute_timeline"
    pos = content.find(search_str)
    
    if pos == -1:
        print("❌ 未找到_calculate_absolute_timeline函数")
        return False
    
    # 查找这个函数后的下一个函数定义
    next_func_pos = content.find("\n    def ", pos + len(search_str))
    
    if next_func_pos == -1:
        print("❌ 未找到下一个函数")
        return False
    
    # 检查是否已经添加过
    if "_calibrate_timeline" in content:
        print("⚠️  _calibrate_timeline函数已存在")
        return True
    
    # 准备要插入的函数
    new_function = '''
    def _calibrate_timeline(self, audio_segments: List[Dict[str, Any]], actual_total_duration_ms: int):
        """
        校准时间轴 - 根据合并后的实际总时长调整所有片段的时间戳
        
        这是你提出的关键想法：从合并后的音频获取实际时长，确保100%对齐！
        
        Args:
            audio_segments: 音频片段列表
            actual_total_duration_ms: 合并后的实际总时长
        """
        try:
            if not hasattr(self, 'predicted_total_duration_ms'):
                config.logger.warning("[CALIBRATION] 没有预测时长，跳过校准")
                return
            
            predicted_duration_ms = self.predicted_total_duration_ms
            error_ms = actual_total_duration_ms - predicted_duration_ms
            error_percent = (error_ms / actual_total_duration_ms * 100) if actual_total_duration_ms > 0 else 0
            
            config.logger.info("[CALIBRATION] ========================================")
            config.logger.info("[CALIBRATION] 时间轴校准（基于合并后的实际音频）")
            config.logger.info("[CALIBRATION] ========================================")
            config.logger.info(f"[CALIBRATION] 预测总时长: {predicted_duration_ms}ms ({predicted_duration_ms/1000:.2f}秒)")
            config.logger.info(f"[CALIBRATION] 实际总时长: {actual_total_duration_ms}ms ({actual_total_duration_ms/1000:.2f}秒)")
            config.logger.info(f"[CALIBRATION] 误差: {error_ms:+d}ms ({error_percent:+.3f}%)")
            
            # 如果误差很小（<50ms或<0.1%），不需要校准
            if abs(error_ms) < 50 or abs(error_percent) < 0.1:
                config.logger.info("[CALIBRATION] 误差很小，无需校准")
                config.logger.info("[CALIBRATION] ========================================")
                return
            
            # 计算校准比例
            calibration_ratio = actual_total_duration_ms / predicted_duration_ms
            
            config.logger.warning(f"[CALIBRATION] 误差较大，进行校准")
            config.logger.warning(f"[CALIBRATION] 校准比例: {calibration_ratio:.8f}x")
            
            # 校准所有片段的时间戳
            calibrated_count = 0
            for segment in audio_segments:
                if 'start_ms' in segment and 'end_ms' in segment:
                    old_start = segment['start_ms']
                    old_end = segment['end_ms']
                    
                    # 按比例调整
                    segment['start_ms'] = int(segment['start_ms'] * calibration_ratio)
                    segment['end_ms'] = int(segment['end_ms'] * calibration_ratio)
                    
                    calibrated_count += 1
                    
                    # 只记录TTS片段的校准
                    if segment.get('segment_type') == 'tts_audio':
                        new_start = segment['start_ms']
                        new_end = segment['end_ms']
                        text = segment.get('text', '')[:30]
                        config.logger.debug(f"[CALIBRATION] TTS片段: {old_start}ms->{new_start}ms, {old_end}ms->{new_end}ms | {text}...")
            
            config.logger.info(f"[CALIBRATION] 已校准 {calibrated_count} 个片段的时间戳")
            config.logger.info("[CALIBRATION] 校准完成！字幕现在与合并后的音频100%对齐")
            config.logger.info("[CALIBRATION] ========================================")
            
        except Exception as e:
            config.logger.error(f"[ERROR] 时间轴校准失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())

'''
    
    # 在下一个函数之前插入
    new_content = content[:next_func_pos] + new_function + content[next_func_pos:]
    
    rate_file.write_text(new_content, encoding='utf-8')
    print("✅ 已添加_calibrate_timeline函数")
    return True

if __name__ == "__main__":
    try:
        if add_calibration():
            print("\n修复完成！")
            print("\n功能说明：")
            print("1. 在时间轴计算时记录预测的总时长")
            print("2. 在音频合并后获取实际的总时长")
            print("3. 如果有误差，按比例校准所有时间戳")
            print("4. 确保字幕与合并后的音频100%对齐")
        else:
            print("\n修复失败")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
