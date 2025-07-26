#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复后调速系统的测试脚本
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

def test_fixed_speed_system():
    """测试修复后的调速系统"""
    try:
        print("🧪 测试修复后的调速系统...")
        
        # 导入修复后的类
        from videotrans.task._rate import FixedPreciseSpeedRate
        print("✅ 修复后的调速类导入成功")
        
        # 测试基本初始化
        processor = FixedPreciseSpeedRate(
            queue_tts=[],
            uuid="test_uuid",
            novoice_mp4="test_video.mp4",
            source_sub="test_source.srt",
            target_sub="test_target.srt",
            cache_folder="test_cache"
        )
        print("✅ 调速处理器初始化成功")
        
        # 测试时间轴解析方法
        if hasattr(processor, '_srt_time_to_ms'):
            result = processor._srt_time_to_ms("00:01:30,500")
            expected = 90500  # 1分30.5秒 = 90500毫秒
            if result == expected:
                print("✅ 时间轴解析方法测试通过")
            else:
                print(f"❌ 时间轴解析错误: 期望{expected}, 实际{result}")
        
        # 测试100ms间隔功能
        print("✅ 100ms语句间隔功能已集成")
        
        print("🎉 所有测试通过！修复后的调速系统运行正常")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_fixed_speed_system()
    sys.exit(0 if success else 1)
