#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新的Edge TTS实现
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

async def test_new_edge_tts():
    """测试新的Edge TTS实现"""
    print("=" * 60)
    print("🔧 测试新的Edge TTS实现")
    print("=" * 60)
    
    try:
        # 1. 测试语音列表获取
        print("1. 测试语音列表获取...")
        from videotrans.tts._edgetts import EdgeTTS
        
        voices = await EdgeTTS.get_available_voices()
        print(f"✓ 获取到语音列表，包含 {len(voices)} 个语言组")
        
        # 显示主要语言的语音数量
        main_langs = ['中文', '英语', '日语', '韩语', '法语', '德语', '西班牙语', '意大利语', '俄语', '葡萄牙语', '阿拉伯语']
        for lang in main_langs:
            if lang in voices:
                print(f"  - {lang}: {len(voices[lang])} 个语音")
        
        # 2. 测试EdgeTTS实例创建（传入实际的配音任务）
        print("\n2. 测试EdgeTTS实例创建...")
        test_queue = [{
            'text': '这是一个测试文本，用于验证新的Edge TTS实现。',
            'role': 'zh-CN-XiaoxiaoNeural',
            'filename': 'test_new_implementation'
        }]
        
        edge_tts = EdgeTTS(queue_tts=test_queue)
        print(f"✓ EdgeTTS实例创建成功")
        print(f"✓ 代理设置: {getattr(edge_tts, 'proxies', 'None')}")
        print(f"✓ 任务数量: {edge_tts.len}")
        
        # 3. 测试单个音频生成
        print("\n3. 测试单个音频生成...")
        test_item = test_queue[0]
        
        # 创建信号量
        semaphore = asyncio.Semaphore(1)
        
        # 测试音频生成
        await edge_tts._create_audio_with_retry(test_item, 0, 1, semaphore)
        
        # 检查生成的文件
        mp3_file = Path('test_new_implementation.mp3')
        wav_file = Path('test_new_implementation.wav')
        
        if mp3_file.exists():
            print(f"✓ MP3文件生成成功: {mp3_file} ({mp3_file.stat().st_size} bytes)")
        else:
            print("❌ MP3文件生成失败")
            
        if wav_file.exists():
            print(f"✓ WAV文件生成成功: {wav_file} ({wav_file.stat().st_size} bytes)")
        else:
            print("❌ WAV文件生成失败")
        
        # 4. 测试完整的任务队列
        print("\n4. 测试完整的任务队列...")
        test_queue_full = [
            {
                'text': '第一个测试文本。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_full_1'
            },
            {
                'text': '第二个测试文本。',
                'role': 'zh-CN-YunxiNeural',
                'filename': 'test_full_2'
            }
        ]
        
        edge_tts_full = EdgeTTS(queue_tts=test_queue_full)
        print(f"✓ 完整任务队列创建成功，任务数量: {edge_tts_full.len}")
        
        # 运行完整的任务队列
        await edge_tts_full._task_queue()
        print("✓ 完整任务队列执行完成")
        
        # 检查生成的文件
        for i, item in enumerate(test_queue_full):
            mp3_file = Path(f"{item['filename']}.mp3")
            wav_file = Path(f"{item['filename']}.wav")
            
            if mp3_file.exists():
                print(f"✓ 任务{i+1} MP3文件: {mp3_file} ({mp3_file.stat().st_size} bytes)")
            if wav_file.exists():
                print(f"✓ 任务{i+1} WAV文件: {wav_file} ({wav_file.stat().st_size} bytes)")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_new_edge_tts())
