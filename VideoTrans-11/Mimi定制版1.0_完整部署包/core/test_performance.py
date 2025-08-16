
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
性能测试脚本
测试修复后的识别性能
"""

import os
import time
import sys
from pathlib import Path

def test_recognition_performance():
    """测试识别性能"""
    print("🧪 开始性能测试...")
    
    # 检查测试文件
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[WARN] 测试文件不存在: {test_audio}")
        return False
    
    # 导入必要的模块
    try:
        from videotrans.recognition import run_recogn
        from performance_monitor import start_performance_monitoring, stop_performance_monitoring
    except ImportError as e:
        print(f"[ERROR] 导入模块失败: {e}")
        return False
    
    # 开始性能监控
    start_performance_monitoring("性能测试")
    
    try:
        # 执行识别测试
        print("[MICROPHONE] 开始识别测试...")
        start_time = time.time()
        
        result = run_recogn(
            recogn_type=1,  # OpenAI Whisper
            model_name="large-v3-turbo",
            audio_file=test_audio,
            detect_language="auto",
            cache_folder="test_cache",
            is_cuda=True
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"[OK] 识别测试完成，耗时: {duration:.2f}秒")
        print(f"[STATS] 识别结果片段数: {len(result) if result else 0}")
        
        # 停止性能监控
        stop_performance_monitoring()
        
        return duration < 120  # 2分钟内完成
        
    except Exception as e:
        print(f"[ERROR] 识别测试失败: {e}")
        stop_performance_monitoring()
        return False

if __name__ == "__main__":
    success = test_recognition_performance()
    if success:
        print("[OK] 性能测试通过")
    else:
        print("[ERROR] 性能测试失败")
