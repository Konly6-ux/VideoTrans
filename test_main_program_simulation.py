#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模拟主程序中Edge TTS使用的测试脚本
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

async def test_main_program_simulation():
    """模拟主程序中的Edge TTS使用"""
    print("=" * 60)
    print("🔧 模拟主程序中的Edge TTS使用")
    print("=" * 60)
    
    try:
        # 1. 模拟sp.py中的get_edge_voices调用
        print("1. 模拟sp.py中的get_edge_voices调用...")
        
        # 模拟sp.py中的逻辑
        try:
            from videotrans.tts._edgetts import EdgeTTS
            import asyncio
            
            # 创建新的事件循环来运行异步方法
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                voices = loop.run_until_complete(EdgeTTS.get_available_voices())
                if voices and any(len(voice_list) > 0 for voice_list in voices.values()):
                    print("✓ Edge TTS语音列表动态获取成功")
                    print(f"  获取到 {len(voices)} 个语言组")
                    
                    # 显示主要语言
                    main_langs = ['中文', '英语', '日语', '韩语', '法语', '德语', '西班牙语', '意大利语', '俄语', '葡萄牙语', '阿拉伯语']
                    for lang in main_langs:
                        if lang in voices:
                            print(f"    - {lang}: {len(voices[lang])} 个语音")
                else:
                    print("⚠ Edge TTS动态获取失败，使用备用语音列表")
            finally:
                loop.close()
                
        except Exception as e:
            print(f"⚠ Edge TTS动态获取失败: {e}，使用备用语音列表")
        
        # 2. 模拟实际的配音任务
        print("\n2. 模拟实际的配音任务...")
        
        # 模拟字幕数据
        subtitle_tasks = [
            {
                'text': '欢迎使用VideoTrans视频翻译工具。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'subtitle_001'
            },
            {
                'text': 'This is a test subtitle for English translation.',
                'role': 'en-US-AriaNeural',
                'filename': 'subtitle_002'
            },
            {
                'text': 'これは日本語の字幕テストです。',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'subtitle_003'
            }
        ]
        
        print(f"✓ 创建了 {len(subtitle_tasks)} 个配音任务")
        
        # 3. 创建EdgeTTS实例并执行任务
        print("\n3. 创建EdgeTTS实例并执行任务...")
        
        from videotrans.tts._edgetts import EdgeTTS
        
        edge_tts = EdgeTTS(queue_tts=subtitle_tasks)
        print(f"✓ EdgeTTS实例创建成功")
        print(f"✓ 任务数量: {edge_tts.len}")
        print(f"✓ 代理设置: {getattr(edge_tts, 'proxies', 'None')}")
        
        # 4. 执行配音任务
        print("\n4. 执行配音任务...")
        
        # 运行任务队列
        await edge_tts._task_queue()
        print("✓ 所有配音任务执行完成")
        
        # 5. 验证生成的文件
        print("\n5. 验证生成的文件...")
        
        generated_files = []
        for i, task in enumerate(subtitle_tasks):
            mp3_file = Path(f"{task['filename']}.mp3")
            wav_file = Path(f"{task['filename']}.wav")
            
            if mp3_file.exists():
                print(f"✓ 任务{i+1} MP3: {mp3_file} ({mp3_file.stat().st_size} bytes)")
                generated_files.append(str(mp3_file))
            else:
                print(f"❌ 任务{i+1} MP3文件缺失")
                
            if wav_file.exists():
                print(f"✓ 任务{i+1} WAV: {wav_file} ({wav_file.stat().st_size} bytes)")
                generated_files.append(str(wav_file))
            else:
                print(f"❌ 任务{i+1} WAV文件缺失")
        
        # 6. 总结
        print("\n" + "=" * 60)
        print("📋 测试总结:")
        print(f"   - 配音任务数量: {len(subtitle_tasks)}")
        print(f"   - 成功生成文件: {len(generated_files)} 个")
        print(f"   - 文件类型: MP3 + WAV")
        
        if len(generated_files) == len(subtitle_tasks) * 2:  # 每个任务应该有MP3和WAV两个文件
            print("\n🎉 所有Edge TTS功能测试通过！")
            print("新的Edge TTS实现在主程序环境中完全可用。")
        else:
            print(f"\n⚠ 部分文件生成失败，成功率: {len(generated_files)}/{len(subtitle_tasks) * 2}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_main_program_simulation())
