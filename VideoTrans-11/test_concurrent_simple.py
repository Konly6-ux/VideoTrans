#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的并发测试
"""

import asyncio
import time
import edge_tts

async def test_concurrent_tts():
    """测试并发TTS"""
    print("🚀 测试Edge TTS并发处理")
    print("=" * 40)
    
    # 测试数据
    test_data = [
        ("こんにちは、世界。", "test1.mp3"),
        ("Hello, world.", "test2.mp3"),
        ("你好，世界。", "test3.mp3"),
        ("Bonjour, le monde.", "test4.mp3"),
        ("Hola, mundo.", "test5.mp3")
    ]
    
    voice = "ja-JP-NanamiNeural"
    
    async def single_task(text, filename, task_id):
        """单个TTS任务"""
        try:
            print(f"  任务{task_id}: 开始...")
            start_time = time.time()
            
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(filename)
            
            end_time = time.time()
            duration = end_time - start_time
            print(f"  任务{task_id}: 完成 ({duration:.2f}秒)")
            return True, duration
        except Exception as e:
            print(f"  任务{task_id}: 失败 - {e}")
            return False, 0
    
    # 顺序处理
    print("\n📊 顺序处理:")
    sequential_start = time.time()
    for i, (text, filename) in enumerate(test_data):
        await single_task(text, filename, i+1)
    sequential_end = time.time()
    sequential_total = sequential_end - sequential_start
    
    # 并发处理
    print("\n⚡ 并发处理:")
    concurrent_start = time.time()
    
    # 创建并发任务
    tasks = []
    for i, (text, filename) in enumerate(test_data):
        task = single_task(text, f"concurrent_{filename}", i+1)
        tasks.append(task)
    
    # 同时执行
    results = await asyncio.gather(*tasks)
    concurrent_end = time.time()
    concurrent_total = concurrent_end - concurrent_start
    
    # 结果对比
    print("\n📈 性能对比:")
    print(f"  顺序处理: {sequential_total:.2f}秒")
    print(f"  并发处理: {concurrent_total:.2f}秒")
    
    if concurrent_total < sequential_total:
        speedup = sequential_total / concurrent_total
        print(f"  ⚡ 加速比: {speedup:.2f}x")
        print("  ✅ 并发处理有效")
    else:
        print("  ⚠️  并发处理没有加速")
    
    # 清理文件
    import os
    for _, filename in test_data:
        for prefix in ["", "concurrent_"]:
            if os.path.exists(f"{prefix}{filename}"):
                os.remove(f"{prefix}{filename}")

if __name__ == "__main__":
    asyncio.run(test_concurrent_tts()) 