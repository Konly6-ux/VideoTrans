#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试Edge TTS角色是否可用
"""

import asyncio
import edge_tts
import tempfile
from pathlib import Path

async def test_voice(voice_name: str, test_text: str = "これはテストです"):
    """测试单个角色"""
    try:
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        communicate = edge_tts.Communicate(test_text, voice_name)
        await communicate.save(tmp_path)
        
        if Path(tmp_path).exists() and Path(tmp_path).stat().st_size > 0:
            print(f"[OK] {voice_name} - 可用")
            Path(tmp_path).unlink()
            return True
        else:
            print(f"[ERROR] {voice_name} - 不可用")
            return False
            
    except Exception as e:
        print(f"[ERROR] {voice_name} - 错误: {str(e)}")
        return False

async def main():
    """测试所有日语角色"""
    voices_to_test = [
        "ja-JP-NanamiNeural",
        "ja-JP-KeitaNeural", 
        "ja-JP-AyaNeural",
        "ja-JP-MaiNeural",
        "ja-JP-NaokiNeural",
        "ja-JP-ShioriNeural"
    ]
    
    print("🧪 测试日语角色可用性...")
    available = []
    
    for voice in voices_to_test:
        if await test_voice(voice):
            available.append(voice)
    
    print(f"\n[STATS] 可用角色: {available}")
    return available

if __name__ == "__main__":
    asyncio.run(main())
