#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细的Edge TTS并发测试
"""

import asyncio
import time
import edge_tts
import os

async def test_edge_tts_detailed():
    """详细的Edge TTS并发测试"""
    print("🔍 详细测试Edge TTS并发性能")
    print("=" * 50)
    
    # 测试数据 - 使用更简单的文本
    test_texts = [
        "Hello.",
        "World.",
        "Test.",
        "Edge.",
        "TTS.",
        "Async.",
        "Python.",
        "Speed.",
        "Fast.",
        "Quick."
    ]
    
    voice = "ja-JP-NanamiNeural"
    
    async def single_tts_task(text, filename, task_id):
        """单个TTS任务"""
        try:
            start_time = time.time()
            
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(filename)
            
            end_time = time.time()
            duration = end_time - start_time
            
            return True, duration
        except Exception as e:
            print(f"   任务{task_id}失败: {e}")
            return False, 0
    
    # 测试不同的并发级别
    concurrent_levels = [1, 2, 3, 4, 5, 6, 8, 10]
    
    results = {}
    
    for max_concurrent in concurrent_levels:
        print(f"\n📊 测试并发级别: {max_concurrent}")
        print("-" * 30)
        
        # 创建信号量控制并发
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def controlled_task(text, filename, task_id):
            """受控的TTS任务"""
            async with semaphore:
                return await single_tts_task(text, filename, task_id)
        
        # 准备任务
        tasks = []
        for i, text in enumerate(test_texts):
            filename = f"test_detailed_{max_concurrent}_{i+1}.mp3"
            task = controlled_task(text, filename, i+1)
            tasks.append(task)
        
        # 执行测试
        start_time = time.time()
        results_list = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        total_time = end_time - start_time
        
        # 分析结果
        success_count = 0
        total_duration = 0
        errors = []
        
        for i, result in enumerate(results_list):
            if isinstance(result, Exception):
                errors.append(f"任务{i+1}: {result}")
            elif isinstance(result, tuple) and result[0]:
                success_count += 1
                total_duration += result[1]
        
        # 计算性能指标
        avg_task_time = total_duration / success_count if success_count > 0 else 0
        theoretical_time = avg_task_time * len(test_texts) / max_concurrent if max_concurrent > 0 else 0
        speedup = theoretical_time / total_time if total_time > 0 else 0
        efficiency = speedup / max_concurrent if max_concurrent > 0 else 0
        
        results[max_concurrent] = {
            'total_time': total_time,
            'success_count': success_count,
            'error_count': len(errors),
            'avg_task_time': avg_task_time,
            'theoretical_time': theoretical_time,
            'speedup': speedup,
            'efficiency': efficiency,
            'errors': errors
        }
        
        print(f"  总耗时: {total_time:.2f}秒")
        print(f"  成功任务: {success_count}/{len(test_texts)}")
        print(f"  失败任务: {len(errors)}")
        print(f"  平均任务时间: {avg_task_time:.2f}秒")
        print(f"  理论时间: {theoretical_time:.2f}秒")
        print(f"  加速比: {speedup:.2f}x")
        print(f"  效率: {efficiency:.2f}")
        
        if errors:
            print(f"  错误详情:")
            for error in errors:
                print(f"    {error}")
        
        # 清理测试文件
        for i in range(len(test_texts)):
            filename = f"test_detailed_{max_concurrent}_{i+1}.mp3"
            if os.path.exists(filename):
                os.remove(filename)
    
    # 分析最佳并发级别
    print(f"\n📈 并发性能分析")
    print("=" * 50)
    
    # 找到最佳配置（基于成功率和速度）
    best_config = None
    best_score = 0
    
    for concurrent, result in results.items():
        success_rate = result['success_count'] / len(test_texts)
        speed_score = 1 / result['total_time'] if result['total_time'] > 0 else 0
        combined_score = success_rate * speed_score
        
        if combined_score > best_score:
            best_score = combined_score
            best_config = {'concurrent': concurrent, **result}
    
    if best_config:
        print(f"✅ 推荐并发级别: {best_config['concurrent']}")
        print(f"   成功率: {best_config['success_count']}/{len(test_texts)}")
        print(f"   总耗时: {best_config['total_time']:.2f}秒")
        print(f"   加速比: {best_config['speedup']:.2f}x")
        print(f"   效率: {best_config['efficiency']:.2f}")
    
    # 详细对比
    print(f"\n📊 详细对比:")
    print(f"{'并发数':<6} {'总耗时':<8} {'成功率':<8} {'加速比':<8} {'效率':<8}")
    print("-" * 50)
    
    for concurrent in sorted(results.keys()):
        result = results[concurrent]
        success_rate = result['success_count'] / len(test_texts) * 100
        print(f"{concurrent:<6} {result['total_time']:<8.2f} {success_rate:<8.1f}% {result['speedup']:<8.2f} {result['efficiency']:<8.2f}")
    
    return results

if __name__ == "__main__":
    results = asyncio.run(test_edge_tts_detailed())
    
    print(f"\n🎯 测试结论:")
    print("=" * 30)
    
    # 分析结果
    total_errors = sum(len(result['errors']) for result in results.values())
    if total_errors > 0:
        print(f"⚠️  测试过程中出现 {total_errors} 个错误")
        print("   这可能表明Edge TTS在高并发下有限制")
    
    # 找到最佳实践配置
    best_practical = None
    for concurrent in [1, 2, 3, 4, 5]:
        if concurrent in results:
            result = results[concurrent]
            if result['success_count'] == len(test_texts):  # 100%成功率
                if best_practical is None or result['total_time'] < best_practical['total_time']:
                    best_practical = {'concurrent': concurrent, **result}
    
    if best_practical:
        print(f"✅ 推荐实践配置: {best_practical['concurrent']}个并发")
        print(f"   确保100%成功率的同时获得最佳性能")
        print(f"   总耗时: {best_practical['total_time']:.2f}秒")
    else:
        print("⚠️  建议使用较低的并发数以确保稳定性")
        print("   推荐使用1-3个并发") 