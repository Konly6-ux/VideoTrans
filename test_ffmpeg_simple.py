#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试FFmpeg转换功能
"""

import os
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_ffmpeg_convert():
    """测试FFmpeg转换功能"""
    print("=== FFmpeg转换测试 ===")
    
    try:
        from videotrans.util import tools
        from videotrans.configure import config
        
        print(f"FFMPEG_BIN: {config.FFMPEG_BIN}")
        print(f"FFMPEG_BIN exists: {os.path.exists(config.FFMPEG_BIN)}")
        
        # 使用现有的测试MP3文件
        test_mp3 = "edge_smoke_batch/sample_01.mp3"
        test_wav = "test_output/test_ffmpeg.wav"
        
        Path("test_output").mkdir(exist_ok=True)
        
        if os.path.exists(test_mp3):
            print(f"测试MP3文件: {test_mp3}")
            print(f"文件大小: {os.path.getsize(test_mp3)} bytes")
            
            # 测试FFmpeg转换
            print("测试FFmpeg转换...")
            result = tools.runffmpeg([
                "-y",
                "-i", test_mp3,
                "-ar", "44100",
                "-ac", "2",
                "-c:a", "pcm_s16le",
                test_wav
            ], force_cpu=True)
            
            print(f"FFmpeg转换结果: {result}")
            
            if os.path.exists(test_wav):
                print(f"✓ 转换成功！输出文件: {test_wav}")
                print(f"输出文件大小: {os.path.getsize(test_wav)} bytes")
                return True
            else:
                print("✗ 转换失败：输出文件不存在")
                return False
        else:
            print("✗ 测试MP3文件不存在")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_tts_simple():
    """测试简单的Edge TTS功能"""
    print("\n=== 简单Edge TTS测试 ===")
    
    try:
        import asyncio
        import edge_tts
        
        async def test_tts():
            com = edge_tts.Communicate("簡単なテスト", "ja-JP-NanamiNeural")
            await com.save("test_output/simple_test.mp3")
            return True
        
        result = asyncio.run(test_tts())
        
        if os.path.exists("test_output/simple_test.mp3"):
            print("✓ Edge TTS测试成功")
            return True
        else:
            print("✗ Edge TTS测试失败")
            return False
            
    except Exception as e:
        print(f"✗ Edge TTS测试失败：{e}")
        return False

def main():
    """主测试函数"""
    print("开始FFmpeg和Edge TTS简单测试...")
    
    # 确保输出目录存在
    Path("test_output").mkdir(exist_ok=True)
    
    # 测试1：FFmpeg转换
    ffmpeg_ok = test_ffmpeg_convert()
    
    # 测试2：简单Edge TTS
    tts_ok = test_edge_tts_simple()
    
    # 总结
    print("\n=== 测试总结 ===")
    print(f"FFmpeg转换测试: {'✓ 通过' if ffmpeg_ok else '✗ 失败'}")
    print(f"Edge TTS测试: {'✓ 通过' if tts_ok else '✗ 失败'}")
    
    if all([ffmpeg_ok, tts_ok]):
        print("\n🎉 所有测试通过！")
        return True
    else:
        print("\n❌ 部分测试失败")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
