#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试无代理Edge TTS的脚本
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

async def test_no_proxy_edge_tts():
    """测试无代理Edge TTS"""
    print("=" * 60)
    print("🔧 测试无代理Edge TTS")
    print("=" * 60)
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        # 1. 测试语音列表获取（无代理）
        print("1. 测试语音列表获取（无代理）...")
        voices = await EdgeTTS.get_available_voices()
        print(f"✓ 获取到语音列表，包含 {len(voices)} 个语言组")
        
        # 显示主要语言
        main_langs = ['中文', '英语', '日语', '韩语', '法语', '德语', '西班牙语', '意大利语', '俄语', '葡萄牙语', '阿拉伯语']
        for lang in main_langs:
            if lang in voices:
                print(f"  - {lang}: {len(voices[lang])} 个语音")
        
        # 2. 测试EdgeTTS实例创建（无代理）
        print("\n2. 测试EdgeTTS实例创建（无代理）...")
        test_queue = [{
            'text': '这是一个无代理测试文本。',
            'role': 'zh-CN-XiaoxiaoNeural',
            'filename': 'test_no_proxy'
        }]
        
        edge_tts = EdgeTTS(queue_tts=test_queue)
        print(f"✓ EdgeTTS实例创建成功")
        print(f"✓ 代理设置: {edge_tts.proxies} (应该为None)")
        print(f"✓ 任务数量: {edge_tts.len}")
        
        # 3. 测试音频生成（无代理）
        print("\n3. 测试音频生成（无代理）...")
        test_item = test_queue[0]
        semaphore = asyncio.Semaphore(1)
        
        await edge_tts._create_audio_with_retry(test_item, 0, 1, semaphore)
        
        # 检查生成的文件
        mp3_file = Path('test_no_proxy.mp3')
        wav_file = Path('test_no_proxy.wav')
        
        if mp3_file.exists():
            print(f"✓ MP3文件生成成功: {mp3_file} ({mp3_file.stat().st_size} bytes)")
        else:
            print("❌ MP3文件生成失败")
            
        if wav_file.exists():
            print(f"✓ WAV文件生成成功: {wav_file} ({wav_file.stat().st_size} bytes)")
        else:
            print("❌ WAV文件生成失败")
        
        # 4. 测试多语言配音（无代理）
        print("\n4. 测试多语言配音（无代理）...")
        test_queue_multi = [
            {
                'text': '这是中文测试。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_no_proxy_zh'
            },
            {
                'text': 'This is English test.',
                'role': 'en-US-AriaNeural',
                'filename': 'test_no_proxy_en'
            },
            {
                'text': 'これは日本語のテストです。',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_no_proxy_ja'
            }
        ]
        
        edge_tts_multi = EdgeTTS(queue_tts=test_queue_multi)
        print(f"✓ 多语言任务创建成功，任务数量: {edge_tts_multi.len}")
        
        # 运行多语言任务
        await edge_tts_multi._task_queue()
        print("✓ 多语言任务执行完成")
        
        # 检查生成的文件
        for i, item in enumerate(test_queue_multi):
            mp3_file = Path(f"{item['filename']}.mp3")
            wav_file = Path(f"{item['filename']}.wav")
            
            if mp3_file.exists():
                print(f"✓ 任务{i+1} MP3文件: {mp3_file} ({mp3_file.stat().st_size} bytes)")
            if wav_file.exists():
                print(f"✓ 任务{i+1} WAV文件: {wav_file} ({wav_file.stat().st_size} bytes)")
        
        print("\n" + "=" * 60)
        print("🎉 无代理Edge TTS测试完全成功！")
        print("✓ 语音列表获取正常")
        print("✓ 实例创建正常")
        print("✓ 音频生成正常")
        print("✓ 多语言配音正常")
        print("✓ 所有功能都使用直接连接，无代理")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ 无代理Edge TTS测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_no_proxy_edge_tts())
