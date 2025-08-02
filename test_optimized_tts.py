#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试优化后的TTS性能
"""

import time
import sys
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

def test_optimized_tts():
    """测试优化后的TTS性能"""
    print("🚀 测试优化后的TTS性能")
    print("=" * 50)
    
    try:
        from videotrans.tts._edgetts_optimized import OptimizedEdgeTTS
        from videotrans.configure import config
        
        # 模拟TTS任务队列
        test_queue = [
            {
                'text': 'こんにちは、世界。',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_opt_1.mp3'
            },
            {
                'text': 'Hello, world.',
                'role': 'ja-JP-NanamiNeural', 
                'filename': 'test_opt_2.mp3'
            },
            {
                'text': '你好，世界。',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_opt_3.mp3'
            },
            {
                'text': 'Bonjour, le monde.',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_opt_4.mp3'
            },
            {
                'text': 'Hola, mundo.',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_opt_5.mp3'
            }
        ]
        
        # 创建优化版本的TTS实例
        tts = OptimizedEdgeTTS(
            queue_tts=test_queue,
            language='ja'
        )
        
        print(f"📊 测试配置:")
        print(f"  并发数: {tts.max_concurrent}")
        print(f"  任务数: {len(test_queue)}")
        print(f"  最大重试次数: {tts.max_retries}")
        
        # 执行测试
        print(f"\n⚡ 开始性能测试...")
        start_time = time.time()
        
        try:
            tts._exec()
            end_time = time.time()
            total_time = end_time - start_time
            
            print(f"\n✅ 测试完成!")
            print(f"  总耗时: {total_time:.2f}秒")
            print(f"  成功任务: {tts.success_count}")
            print(f"  失败任务: {tts.error_count}")
            print(f"  平均每个任务: {total_time/len(test_queue):.2f}秒")
            
            # 清理测试文件
            for task in test_queue:
                if Path(task['filename']).exists():
                    Path(task['filename']).unlink()
            
            return True
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 测试初始化失败: {e}")
        return False

if __name__ == "__main__":
    success = test_optimized_tts()
    if success:
        print("\n✅ 优化后的TTS测试通过")
    else:
        print("\n❌ 优化后的TTS测试失败") 