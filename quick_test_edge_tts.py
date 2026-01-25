#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试 Edge TTS 是否可用
"""

import sys
import asyncio
import tempfile
import os

async def quick_test():
    """快速测试"""
    try:
        import edge_tts
        print(f"✅ edge-tts 版本: {edge_tts.__version__}")
        
        # 测试语音合成
        communicate = edge_tts.Communicate("测试", voice="zh-CN-XiaoxiaoNeural")
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
            temp_file = f.name
        
        try:
            await asyncio.wait_for(communicate.save(temp_file), timeout=10)
            
            if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                print(f"✅ Edge TTS 可用")
                return True
            else:
                print(f"❌ Edge TTS 不可用（文件生成失败）")
                return False
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
    
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Edge TTS 不可用: {error_msg[:100]}")
        
        if "403" in error_msg:
            print(f"   原因: Microsoft 服务端拒绝访问（403 错误）")
            print(f"   这是服务端问题，不是代码问题")
        
        return False

if __name__ == "__main__":
    print("快速测试 Edge TTS...")
    print("-" * 60)
    result = asyncio.run(quick_test())
    print("-" * 60)
    
    if result:
        print("\n结论: Edge TTS 正常工作")
    else:
        print("\n结论: Edge TTS 当前不可用")
        print("建议: 运行 python diagnose_edge_tts_status.py 获取详细诊断")
    
    sys.exit(0 if result else 1)
