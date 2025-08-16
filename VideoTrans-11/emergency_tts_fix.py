
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS音频紧急修复脚本
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def emergency_tts_fix():
    """紧急TTS修复"""
    print("🚨 执行紧急TTS修复...")
    
    # 1. 清理所有缓存
    temp_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Temp")
    dubbing_cache = os.path.join(temp_dir, "dubbing_cache")
    
    if os.path.exists(dubbing_cache):
        shutil.rmtree(dubbing_cache)
        print("[OK] 清理TTS缓存")
    
    # 2. 重新创建缓存目录
    os.makedirs(dubbing_cache, exist_ok=True)
    print("[OK] 重新创建缓存目录")
    
    # 3. 测试TTS连接
    try:
        import edge_tts
        print("[OK] Edge-TTS模块可用")
    except ImportError:
        print("[ERROR] Edge-TTS模块不可用，请安装: pip install edge-tts")
        return False
    
    # 4. 创建测试音频
    test_file = os.path.join(dubbing_cache, "emergency_test.mp3")
    try:
        import asyncio
        
        async def create_test():
            communicate = edge_tts.Communicate("测试音频", "zh-CN-XiaoxiaoNeural")
            await communicate.save(test_file)
        
        asyncio.run(create_test())
        
        if os.path.exists(test_file) and os.path.getsize(test_file) > 1024:
            print("[OK] 测试音频创建成功")
            return True
        else:
            print("[ERROR] 测试音频创建失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] 测试音频创建异常: {e}")
        return False

if __name__ == "__main__":
    success = emergency_tts_fix()
    if success:
        print("[SUCCESS] 紧急修复完成，请重新尝试TTS功能")
    else:
        print("[WARN]  紧急修复失败，请检查网络连接和依赖")
