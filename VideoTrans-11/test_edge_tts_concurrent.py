#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge TTS并发处理
"""

import asyncio
import time
import sys
import os
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

def test_edge_tts_concurrent():
    """测试Edge TTS是否支持并发处理"""
    print("🔍 测试Edge TTS并发处理能力")
    print("=" * 50)
    
    try:
        # 检查edge-tts是否可用
        try:
            import edge_tts
            print("✅ edge-tts库已安装")
        except ImportError:
            print("❌ edge-tts库未安装")
            return False
        
        # 测试并发处理
        async def test_concurrent_tts():
            """测试并发TTS处理"""
            print("\n🚀 开始并发测试...")
            
            # 测试参数
            test_texts = [
                "こんにちは、世界。",
                "Hello, world.",
                "你好，世界。"
            ]
            
            voice = "ja-JP-NanamiNeural"
            output_files = [
                "test_concurrent_1.mp3",
                "test_concurrent_2.mp3", 
                "test_concurrent_3.mp3"
            ]
            
            async def single_tts_task(text, output_file, task_id):
                """单个TTS任务"""
                try:
                    print(f"  任务{task_id}: 开始处理...")
                    start_time = time.time()
                    
                    communicate = edge_tts.Communicate(text, voice)
                    await communicate.save(output_file)
                    
                    end_time = time.time()
                    duration = end_time - start_time
                    print(f"  任务{task_id}: 完成 ({duration:.2f}秒)")
                    
                    return True, duration
                except Exception as e:
                    print(f"  任务{task_id}: 失败 - {e}")
                    return False, 0
            
            # 顺序处理测试
            print("\n📊 顺序处理测试:")
            sequential_start = time.time()
            sequential_results = []
            
            for i, (text, output_file) in enumerate(zip(test_texts, output_files)):
                success, duration = await single_tts_task(text, output_file, i+1)
                sequential_results.append((success, duration))
            
            sequential_end = time.time()
            sequential_total = sequential_end - sequential_start
            
            # 并发处理测试
            print("\n⚡ 并发处理测试:")
            concurrent_start = time.time()
            
            # 创建并发任务
            tasks = []
            for i, (text, output_file) in enumerate(zip(test_texts, output_files)):
                task = single_tts_task(text, f"concurrent_{output_file}", i+1)
                tasks.append(task)
            
            # 同时执行所有任务
            concurrent_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            concurrent_end = time.time()
            concurrent_total = concurrent_end - concurrent_start
            
            # 分析结果
            print("\n📈 性能对比:")
            print(f"  顺序处理总时间: {sequential_total:.2f}秒")
            print(f"  并发处理总时间: {concurrent_total:.2f}秒")
            
            if concurrent_total < sequential_total:
                speedup = sequential_total / concurrent_total
                print(f"  ⚡ 并发加速比: {speedup:.2f}x")
                print("  ✅ Edge TTS支持并发处理")
                return True
            else:
                print("  ⚠️  并发处理没有明显加速")
                print("  ❓ Edge TTS可能不支持并发或有限制")
                return False
        
        # 运行测试
        result = asyncio.run(test_concurrent_tts())
        
        # 清理测试文件
        for file in ["test_concurrent_1.mp3", "test_concurrent_2.mp3", "test_concurrent_3.mp3",
                    "concurrent_test_concurrent_1.mp3", "concurrent_test_concurrent_2.mp3", "concurrent_test_concurrent_3.mp3"]:
            if os.path.exists(file):
                os.remove(file)
        
        return result
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_edge_tts_concurrent()
    if success:
        print("\n✅ Edge TTS并发测试通过，可以实施并发优化")
    else:
        print("\n❌ Edge TTS并发测试失败，建议保持顺序处理") 