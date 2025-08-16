#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强TTS处理器 - 修复配音内容长度限制问题
确保配音文本完整性和质量，支持长文本配音
"""

import os
import re
import time
import copy
import hashlib
from pathlib import Path
from typing import List, Dict

class EnhancedTTSProcessor:
    """增强的TTS处理器 - 修复配音问题"""
    
    def __init__(self):
        self.min_text_length = 1  # 最小文本长度
        self.max_text_length = 5000  # 大幅增加最大文本长度，支持长文本配音
        
    def validate_text(self, text: str) -> str:
        """验证和清理文本 - 修复版本"""
        if not text:
            return " "
        
        # 基本清理
        cleaned_text = text.strip()
        
        # 移除HTML标签
        cleaned_text = re.sub(r'</?[a-zA-Z]+>', '', cleaned_text)
        
        # 规范化换行符
        cleaned_text = re.sub(r'\n{2,}', '\n', cleaned_text)
        
        # 移除首尾的特殊字符
        if cleaned_text and cleaned_text[0] in ['-', '[']:
            cleaned_text = cleaned_text[1:]
        if cleaned_text and len(cleaned_text) > 0 and cleaned_text[-1] in ['-', ']']:
            cleaned_text = cleaned_text[:-1]
        
        # 确保文本不为空
        if not cleaned_text or len(cleaned_text.strip()) < self.min_text_length:
            return " "
        
        # [HOT] 修复：移除文本长度限制，支持长文本配音
        # 不再截断文本，保持完整内容
        # if len(cleaned_text) > self.max_text_length:
        #     cleaned_text = cleaned_text[:self.max_text_length] + "..."
        
        return cleaned_text
    
    def process_subtitles(self, subtitle_file: str) -> List[Dict]:
        """处理字幕文件，确保文本完整性"""
        try:
            from videotrans.util import tools
            
            # 获取字幕列表
            subs = tools.get_subtitle_from_srt(subtitle_file)
            processed_subs = []
            
            for i, sub in enumerate(subs):
                # 验证文本
                original_text = sub['text']
                validated_text = self.validate_text(original_text)
                
                # 如果文本被过度清理，使用原始文本
                if len(validated_text.strip()) < len(original_text.strip()) * 0.5:
                    validated_text = original_text.strip()
                
                # 更新字幕对象
                sub['text'] = validated_text
                processed_subs.append(sub)
                
                print(f"处理字幕 {i+1}: '{original_text[:30]}...' -> '{validated_text[:30]}...'")
            
            return processed_subs
            
        except Exception as e:
            print(f"处理字幕失败: {e}")
            return []
    
    def create_tts_queue(self, subs: List[Dict], voice_role: str, rate: str, 
                         volume: str, pitch: str, tts_type: int) -> List[Dict]:
        """创建TTS队列，确保每个文本都被正确处理"""
        queue_tts = []
        
        for i, sub in enumerate(subs):
            if sub['end_time'] <= sub['start_time']:
                continue
            
            # 确保文本不为空
            if not sub['text'] or len(sub['text'].strip()) < 1:
                print(f"跳过空文本字幕 {i+1}")
                continue
            
            # 创建TTS任务
            filename_md5 = self._get_md5(f"{tts_type}-{sub['start_time']}-{sub['end_time']}-{voice_role}-{rate}-{volume}-{pitch}-{len(sub['text'])}-{i}")
            
            tts_task = {
                "text": sub['text'],
                "role": voice_role,
                "start_time": sub['start_time'],
                "end_time": sub['end_time'],
                "rate": rate,
                "startraw": sub['startraw'],
                "endraw": sub['endraw'],
                "volume": volume,
                "pitch": pitch,
                "tts_type": tts_type,
                "filename": f"temp/dubbing_cache/{filename_md5}.mp3"
            }
            
            queue_tts.append(tts_task)
        
        return queue_tts
    
    def _get_md5(self, text: str) -> str:
        """生成MD5哈希"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()

# 使用示例
if __name__ == "__main__":
    processor = EnhancedTTSProcessor()
    print("[OK] 增强TTS处理器创建完成 - 已修复文本长度限制问题") 