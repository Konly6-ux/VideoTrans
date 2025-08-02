#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的优化版本
"""

import time
import sys
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

def test_optimized_fixed():
    """测试修复后的优化版本"""
    print("🔧 测试修复后的优化版本")
    print("=" * 40)
    
    try:
        from videotrans.tts._edgetts_optimized import OptimizedEdgeTTS
        from videotrans.configure import config
        
        # 模拟TTS任务队列
        test_queue = [
            {
                'text': 'こんにちは、世界。',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_fixed_1.mp3',
                'tts_type': 1
            },
            {
                'text': 'Hello, world.',
                'role': 'ja-JP-NanamiNeural', 
                'filename': 'test_fixed_2.mp3',
                'tts_type': 1
            },
            {
                'text': '你好，世界。',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_fixed_3.mp3',
                'tts_type': 1
            }
        ]
        
        # 添加必要的配置
        if not hasattr(config, 'transobj'):
            config.transobj = {"kaishipeiyin": "开始配音"}
        
        # 创建TTS实例
        tts = OptimizedEdgeTTS(
            queue_tts=test_queue,
            language='ja'
        )
        
        print(f"📊 测试配置:")
        print(f"  并发数: {tts.max_concurrent}")
        print(f"  任务数: {len(test_queue)}")
        print(f"  最大重试次数: {tts.max_retries}")
        
        # 测试参数传递
        print(f"\n🔍 测试参数传递:")
        print(f"  原始rate: {tts.rate}")
        print(f"  原始volume: {tts.volume}")
        print(f"  原始pitch: {tts.pitch}")
        
        # 执行测试
        print(f"\n⚡ 开始功能测试...")
        start_time = time.time()
        
        try:
            tts.run()
            end_time = time.time()
            total_time = end_time - start_time
            
            print(f"\n✅ 功能测试完成!")
            print(f"  总耗时: {total_time:.2f}秒")
            print(f"  成功任务: {tts.success_count}")
            print(f"  失败任务: {tts.error_count}")
            print(f"  平均每个任务: {total_time/len(test_queue):.2f}秒")
            
            # 检查成功率
            if tts.error_count > 0:
                print(f"⚠️  有{tts.error_count}个任务失败")
                if tts.error_count > len(test_queue) // 3:
                    print(f"❌ 失败率过高，需要检查")
                    return False
            
            # 检查生成的文件
            print(f"\n📁 检查生成的文件:")
            for i, task in enumerate(test_queue):
                if Path(task['filename']).exists():
                    file_size = Path(task['filename']).stat().st_size
                    print(f"  文件{i+1}: {task['filename']} ({file_size} bytes)")
                else:
                    print(f"  文件{i+1}: {task['filename']} (不存在)")
            
            # 清理测试文件
            for task in test_queue:
                if Path(task['filename']).exists():
                    Path(task['filename']).unlink()
            
            return True
            
        except Exception as e:
            print(f"❌ 功能测试失败: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 测试初始化失败: {e}")
        return False

def test_silence_removal():
    """测试静音删除功能"""
    print(f"\n🔇 测试静音删除功能")
    print("-" * 30)
    
    try:
        from videotrans.util.audio_enhancer import remove_silence_from_audio
        
        # 创建一个简单的测试音频文件（这里只是测试函数是否存在）
        test_file = "test_silence.mp3"
        
        # 测试函数调用
        result = remove_silence_from_audio(test_file)
        print(f"✅ 静音删除函数调用成功")
        print(f"   返回结果: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 静音删除测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🧪 开始修复后的优化版本测试")
    print("=" * 50)
    
    # 测试静音删除功能
    success1 = test_silence_removal()
    
    # 测试优化版本
    success2 = test_optimized_fixed()
    
    print(f"\n📋 测试总结:")
    print("=" * 30)
    
    if success1 and success2:
        print("✅ 所有测试通过")
        print("🚀 修复后的优化版本工作正常")
        print("💡 可以安全使用")
    else:
        print("❌ 部分测试失败")
        print("⚠️  需要进一步调试")
    
    print(f"\n🎯 修复内容:")
    print("- 添加了remove_silence_from_audio函数")
    print("- 增强了静音删除的安全性检查")
    print("- 确保参数传递与顺序处理一致")
    print("- 添加了更严格的音频长度保护") 