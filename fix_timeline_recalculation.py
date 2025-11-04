#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复时间轴重新计算 - 这是字幕对齐的关键！
"""

import re
from pathlib import Path

def fix_timeline():
    """在_merge_all_segments函数中添加时间轴重新计算逻辑"""
    
    rate_file = Path("videotrans/task/_rate.py")
    content = rate_file.read_text(encoding='utf-8')
    
    # 查找第一个_merge_all_segments函数
    pattern = r'(    def _merge_all_segments\(self, audio_segments.*?\n.*?""".*?""")\n(        try:\n            if len\(audio_segments\) != len\(video_segments\):.*?\n                return False\n                \n            # 合并音频片段)'
    
    replacement = r'''\1
        try:
            if len(audio_segments) != len(video_segments):
                config.logger.error(f"音频片段数量({len(audio_segments)})与视频片段数量({len(video_segments)})不匹配")
                return False
            
            # [CRITICAL] 重新计算音频片段的绝对时间轴
            # 这是字幕对齐的核心！原始字幕的时间是基于原视频的，
            # 但我们生成的是全新的音频，必须重新计算时间轴！
            config.logger.info("[TIMELINE] 重新计算音频片段的绝对时间轴...")
            cumulative_time_ms = 0
            
            for i, segment in enumerate(audio_segments):
                # 获取实际音频时长（从实际生成的音频文件）
                audio_file = segment.get('audio_file')
                if audio_file and Path(audio_file).exists():
                    actual_duration_ms = self._get_audio_duration_ms(audio_file)
                else:
                    actual_duration_ms = segment.get('duration_ms', 0)
                
                # 重新设置绝对时间（覆盖原始字幕的时间）
                segment['start_time_ms'] = cumulative_time_ms
                segment['end_time_ms'] = cumulative_time_ms + actual_duration_ms
                segment['duration_ms'] = actual_duration_ms
                
                # 累加时间
                cumulative_time_ms += actual_duration_ms
                
                # 日志
                segment_type = segment.get('segment_type', 'unknown')
                text = segment.get('text', '')[:30] if segment.get('text') else ''
                if segment_type in ['tts_audio', 'tts_processed']:
                    config.logger.info(f"[TIMELINE] 片段{i+1} ({segment_type}): {segment['start_time_ms']}ms - {segment['end_time_ms']}ms ({actual_duration_ms}ms) | {text}...")
            
            config.logger.info(f"[TIMELINE] 时间轴重新计算完成，总时长: {cumulative_time_ms}ms ({cumulative_time_ms/1000:.2f}秒)")
                
            # 合并音频片段'''
    
    # 只替换第一个匹配
    new_content, count = re.subn(pattern, replacement, content, count=1, flags=re.DOTALL)
    
    if count > 0:
        rate_file.write_text(new_content, encoding='utf-8')
        print(f"✅ 已添加时间轴重新计算逻辑")
        return True
    else:
        print("❌ 未找到匹配的代码位置")
        print("\n尝试手动查找...")
        
        # 手动查找并插入
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'def _merge_all_segments(self, audio_segments' in line:
                print(f"找到函数定义在第 {i+1} 行")
                # 查找"# 合并音频片段"
                for j in range(i, min(i+50, len(lines))):
                    if '# 合并音频片段' in lines[j]:
                        print(f"找到插入位置在第 {j+1} 行")
                        
                        # 插入时间轴重新计算代码
                        insert_code = '''            
            # [CRITICAL] 重新计算音频片段的绝对时间轴
            # 这是字幕对齐的核心！原始字幕的时间是基于原视频的，
            # 但我们生成的是全新的音频，必须重新计算时间轴！
            config.logger.info("[TIMELINE] 重新计算音频片段的绝对时间轴...")
            cumulative_time_ms = 0
            
            for i, segment in enumerate(audio_segments):
                # 获取实际音频时长（从实际生成的音频文件）
                audio_file = segment.get('audio_file')
                if audio_file and Path(audio_file).exists():
                    actual_duration_ms = self._get_audio_duration_ms(audio_file)
                else:
                    actual_duration_ms = segment.get('duration_ms', 0)
                
                # 重新设置绝对时间（覆盖原始字幕的时间）
                segment['start_time_ms'] = cumulative_time_ms
                segment['end_time_ms'] = cumulative_time_ms + actual_duration_ms
                segment['duration_ms'] = actual_duration_ms
                
                # 累加时间
                cumulative_time_ms += actual_duration_ms
                
                # 日志
                segment_type = segment.get('segment_type', 'unknown')
                text = segment.get('text', '')[:30] if segment.get('text') else ''
                if segment_type in ['tts_audio', 'tts_processed']:
                    config.logger.info(f"[TIMELINE] 片段{i+1} ({segment_type}): {segment['start_time_ms']}ms - {segment['end_time_ms']}ms ({actual_duration_ms}ms) | {text}...")
            
            config.logger.info(f"[TIMELINE] 时间轴重新计算完成，总时长: {cumulative_time_ms}ms ({cumulative_time_ms/1000:.2f}秒)")
                
'''
                        lines.insert(j, insert_code)
                        new_content = '\n'.join(lines)
                        rate_file.write_text(new_content, encoding='utf-8')
                        print("✅ 已手动插入时间轴重新计算逻辑")
                        return True
                break
        
        print("❌ 无法找到插入位置")
        return False

if __name__ == "__main__":
    try:
        if fix_timeline():
            print("\n" + "="*60)
            print("修复完成！")
            print("="*60)
            print("\n核心修复：")
            print("1. 在音频合并前重新计算每个片段的绝对时间")
            print("2. 使用实际生成的音频文件的时长")
            print("3. 覆盖原始字幕的时间（原始时间已无效）")
            print("4. 累加计算新的时间轴")
            print("\n这样字幕时间 = 实际音频时间，100%对齐！")
        else:
            print("\n修复失败，请检查代码")
    except Exception as e:
        print(f"\n❌ 修复过程出错: {e}")
        import traceback
        traceback.print_exc()
