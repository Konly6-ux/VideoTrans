#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细测试Edge TTS功能，逐步诊断问题
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_edge_tts_step_by_step():
    """逐步测试Edge TTS的每个环节"""
    print("=== Edge TTS逐步测试 ===")
    
    try:
        from videotrans.tts.__init__ import run, EDGE_TTS
        from videotrans.configure import config
        
        print("✓ 模块导入成功")
        
        # 准备测试队列
        queue = [
            {
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト音声合成',
                'filename': 'test_output/step_test',
                'tts_type': EDGE_TTS,
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz',
            },
        ]
        
        # 设置应用状态
        config.current_status = 'ing'
        config.box_tts = 'ing'
        config.settings['remove_silence'] = False
        config.settings['dubbing_thread'] = 1  # 使用单线程避免并发问题
        
        print("✓ 应用状态配置完成")
        
        # 清除代理设置
        for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        print("✓ 代理设置清除完成")
        
        # 运行TTS
        print("开始运行TTS...")
        run(queue_tts=queue, language='ja', inst=None, uuid='step_test', play=False, is_test=False)
        
        # 检查输出文件
        mp3_file = Path("test_output/step_test.mp3")
        wav_file = Path("test_output/step_test.wav")
        
        print(f"MP3文件存在: {mp3_file.exists()}")
        if mp3_file.exists():
            print(f"MP3文件大小: {mp3_file.stat().st_size} bytes")
        
        print(f"WAV文件存在: {wav_file.exists()}")
        if wav_file.exists():
            print(f"WAV文件大小: {wav_file.stat().st_size} bytes")
        
        if wav_file.exists() and wav_file.stat().st_size > 1000:
            print("✓ 测试成功！")
            return True
        else:
            print("✗ 测试失败：输出文件异常")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_tts_direct():
    """直接测试Edge TTS，不使用应用流程"""
    print("\n=== 直接Edge TTS测试 ===")
    
    try:
        import edge_tts
        import aiohttp
        
        async def test_direct():
            # 测试1：基本TTS
            print("测试1：基本TTS...")
            com = edge_tts.Communicate("テスト", "ja-JP-NanamiNeural")
            await com.save("test_output/direct_test.mp3")
            
            if os.path.exists("test_output/direct_test.mp3"):
                size = os.path.getsize("test_output/direct_test.mp3")
                print(f"✓ 基本TTS成功，文件大小: {size} bytes")
                
                # 测试2：FFmpeg转换
                print("测试2：FFmpeg转换...")
                from videotrans.util import tools
                result = tools.runffmpeg([
                    "-y",
                    "-i", "test_output/direct_test.mp3",
                    "-ar", "44100",
                    "-ac", "2",
                    "-c:a", "pcm_s16le",
                    "test_output/direct_test.wav"
                ], force_cpu=True)
                
                if result and os.path.exists("test_output/direct_test.wav"):
                    wav_size = os.path.getsize("test_output/direct_test.wav")
                    print(f"✓ FFmpeg转换成功，WAV文件大小: {wav_size} bytes")
                    return True
                else:
                    print("✗ FFmpeg转换失败")
                    return False
            else:
                print("✗ 基本TTS失败：文件未生成")
                return False
        
        result = asyncio.run(test_direct())
        return result
        
    except Exception as e:
        print(f"✗ 直接测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("开始Edge TTS详细测试...")
    
    # 确保输出目录存在
    Path("test_output").mkdir(exist_ok=True)
    
    # 测试1：直接Edge TTS
    direct_ok = test_edge_tts_direct()
    
    # 测试2：应用流程Edge TTS
    app_ok = test_edge_tts_step_by_step()
    
    # 总结
    print("\n=== 测试总结 ===")
    print(f"直接Edge TTS测试: {'✓ 通过' if direct_ok else '✗ 失败'}")
    print(f"应用流程Edge TTS测试: {'✓ 通过' if app_ok else '✗ 失败'}")
    
    if all([direct_ok, app_ok]):
        print("\n🎉 所有测试通过！Edge TTS完全可用！")
        return True
    else:
        print("\n❌ 部分测试失败，需要进一步排查")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
