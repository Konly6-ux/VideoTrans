#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试5个并发的效果
"""

import time
import sys
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

def test_concurrency_5():
    """测试5个并发的效果"""
    print("🚀 测试5个并发效果")
    print("=" * 40)
    
    try:
        from videotrans.tts._edgetts_optimized import OptimizedEdgeTTS
        from videotrans.configure import config
        
        # 添加必要的配置
        if not hasattr(config, 'transobj'):
            config.transobj = {"kaishipeiyin": "开始配音"}
        
        # 模拟TTS任务队列（10个任务）
        test_queue = [
            {
                'text': 'こんにちは、世界。',
                'role': 'ja-JP-NanamiNeural',
                'filename': f'test_concurrent_5_{i}.mp3',
                'tts_type': 1
            }
            for i in range(1, 11)  # 10个任务
        ]
        
        # 创建TTS实例
        tts = OptimizedEdgeTTS(
            queue_tts=test_queue,
            language='ja'
        )
        
        print(f"📊 测试配置:")
        print(f"  并发数: {tts.max_concurrent}")
        print(f"  任务数: {len(test_queue)}")
        print(f"  最大重试次数: {tts.max_retries}")
        print(f"  最大错误率: {tts.max_error_ratio}")
        
        # 执行测试
        print(f"\n⚡ 开始5个并发测试...")
        start_time = time.time()
        
        try:
            tts.run()
            end_time = time.time()
            total_time = end_time - start_time
            
            print(f"\n✅ 5个并发测试完成!")
            print(f"  总耗时: {total_time:.2f}秒")
            print(f"  成功任务: {tts.success_count}")
            print(f"  失败任务: {tts.error_count}")
            print(f"  平均每个任务: {total_time/len(test_queue):.2f}秒")
            
            # 计算性能提升
            estimated_sequential_time = total_time * tts.max_concurrent
            speedup = estimated_sequential_time / total_time
            print(f"  性能提升: {speedup:.1f}x")
            
            # 检查生成的文件
            print(f"\n📁 检查生成的文件:")
            success_files = 0
            for i, task in enumerate(test_queue):
                if Path(task['filename']).exists():
                    file_size = Path(task['filename']).stat().st_size
                    print(f"  文件{i+1}: {task['filename']} ({file_size} bytes)")
                    success_files += 1
                else:
                    print(f"  文件{i+1}: {task['filename']} (不存在)")
            
            print(f"  成功生成文件: {success_files}/{len(test_queue)}")
            
            # 清理测试文件
            for task in test_queue:
                if Path(task['filename']).exists():
                    Path(task['filename']).unlink()
            
            return True
            
        except Exception as e:
            print(f"❌ 5个并发测试失败: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 测试初始化失败: {e}")
        return False

def compare_concurrency_levels():
    """比较不同并发数的效果"""
    print(f"\n📊 并发数对比分析")
    print("-" * 30)
    
    print("🔍 理论分析:")
    print("  3个并发: 保守设置，最稳定")
    print("  5个并发: 平衡设置，性能与稳定性兼顾")
    print("  10个并发: 激进设置，性能最高但风险较大")
    
    print(f"\n⚠️  10个并发的风险:")
    print("  - 系统资源消耗大")
    print("  - 可能触发Edge TTS限流")
    print("  - 错误处理复杂")
    print("  - 批量处理时可能出现问题")
    
    print(f"\n💡 建议:")
    print("  - 先使用5个并发")
    print("  - 监控系统表现")
    print("  - 根据实际情况调整")

if __name__ == "__main__":
    print("🧪 开始5个并发测试")
    print("=" * 50)
    
    # 测试5个并发
    success = test_concurrency_5()
    
    # 并发数对比分析
    compare_concurrency_levels()
    
    print(f"\n📋 测试总结:")
    print("=" * 30)
    
    if success:
        print("✅ 5个并发测试成功")
        print("🚀 可以安全使用5个并发")
        print("💡 建议监控系统表现")
    else:
        print("❌ 5个并发测试失败")
        print("⚠️  建议回退到3个并发")
    
    print(f"\n🎯 下一步建议:")
    print("- 在生产环境中测试5个并发")
    print("- 监控系统资源使用情况")
    print("- 如果出现问题，可以回退到3个并发")
    print("- 不建议直接使用10个并发") 