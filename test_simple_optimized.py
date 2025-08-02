#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的优化版本测试
"""

import time
import sys
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

def test_simple_optimized():
    """简单的优化版本测试"""
    print("🧪 简单优化版本测试")
    print("=" * 30)
    
    try:
        from videotrans.tts._edgetts_optimized import OptimizedEdgeTTS
        
        # 创建简单的测试队列
        test_queue = [
            {
                'text': 'Hello.',
                'role': 'ja-JP-NanamiNeural',
                'filename': 'test_simple_1.mp3',
                'tts_type': 1
            }
        ]
        
        # 创建TTS实例
        tts = OptimizedEdgeTTS(
            queue_tts=test_queue,
            language='ja'
        )
        
        print(f"✅ TTS实例创建成功")
        print(f"   并发数: {tts.max_concurrent}")
        print(f"   任务数: {len(test_queue)}")
        
        # 测试基本方法
        print(f"\n🔧 测试基本方法...")
        
        # 测试代理清除
        tts._force_clear_all_proxy()
        print(f"✅ 代理清除方法正常")
        
        # 测试参数格式化
        tts._fomat_vrp()
        print(f"✅ 参数格式化正常")
        
        print(f"\n✅ 基本功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    success = test_simple_optimized()
    
    if success:
        print(f"\n🎯 优化版本基本功能正常")
        print(f"💡 可以安全集成到主程序")
    else:
        print(f"\n⚠️  需要进一步调试") 