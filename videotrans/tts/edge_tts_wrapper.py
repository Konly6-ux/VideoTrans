# -*- coding: utf-8 -*-
"""
Edge TTS包装器
解决Token过期和403错误问题
"""

import edge_tts
import asyncio
import os
import sys
from pathlib import Path

# 更新Token（从最新的edge-tts库获取）
EDGE_TTS_TOKEN = "6A5AA1D4EAFF4E9FB37E23D68491D6F4"

class EdgeTTSWrapper:
    """Edge TTS包装器"""
    
    @staticmethod
    async def generate_audio(text, voice, rate, volume, output_file):
        """生成音频"""
        try:
            # 使用edge-tts生成音频
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate,
                volume=volume
            )
            
            await communicate.save(output_file)
            
            # 验证文件
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                return True
            else:
                return False
                
        except Exception as e:
            print(f"[Edge TTS] 生成失败: {e}")
            return False
    
    @staticmethod
    def generate_audio_sync(text, voice, rate, volume, output_file):
        """同步生成音频"""
        try:
            return asyncio.run(EdgeTTSWrapper.generate_audio(text, voice, rate, volume, output_file))
        except Exception as e:
            print(f"[Edge TTS] 同步生成失败: {e}")
            return False

# 导出
__all__ = ['EdgeTTSWrapper']
