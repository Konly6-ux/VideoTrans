#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS修复测试脚本
测试修复后的Edge TTS是否能正常工作
"""

import sys
import os
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入必要的模块
try:
    from videotrans.configure import config
    from videotrans.tts._edgetts import EdgeTTS
    print("[OK] 成功导入Edge TTS模块")
except ImportError as e:
    print(f"[ERROR] 导入模块失败: {e}")
    sys.exit(1)

def test_edge_tts():
    """测试Edge TTS功能"""
    print("[START] 开始测试Edge TTS修复...")
    print("=" * 50)
    
    # 创建测试输出目录
    test_output_dir = Path("test_output")
    test_output_dir.mkdir(exist_ok=True)
    
    # 测试配置
    test_text = "Hello, this is a test of Edge TTS service."
    test_voice = "en-US-AriaNeural"
    output_file = test_output_dir / "test_edge_tts.wav"
    
    try:
        # 初始化Edge TTS
        print(f"[TEST] 初始化Edge TTS...")
        edge_tts = EdgeTTS(
            text=test_text,
            voice=test_voice,
            rate="+0%",
            volume="+0%",
            pitch="+0Hz"
        )
        
        # 设置输出文件
        edge_tts.queue_tts = [{
            'text': test_text,
            'filename': str(output_file)
        }]
        
        print(f"[TEST] 开始TTS合成...")
        print(f"[TEST] 文本: {test_text}")
        print(f"[TEST] 语音: {test_voice}")
        print(f"[TEST] 输出: {output_file}")
        
        # 执行TTS
        edge_tts.run()
        
        # 检查输出文件
        if output_file.exists() and output_file.stat().st_size > 0:
            print(f"[SUCCESS] Edge TTS测试成功！")
            print(f"[SUCCESS] 输出文件: {output_file}")
            print(f"[SUCCESS] 文件大小: {output_file.stat().st_size} bytes")
            return True
        else:
            print(f"[ERROR] 输出文件不存在或为空")
            return False
            
    except Exception as e:
        print(f"[ERROR] Edge TTS测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("Edge TTS修复验证工具")
    print("=" * 50)
    
    # 测试Edge TTS
    success = test_edge_tts()
    
    print("=" * 50)
    if success:
        print("[RESULT] ✅ Edge TTS修复成功，服务正常工作")
        print("[TIP] 现在可以正常使用Edge TTS进行配音了")
    else:
        print("[RESULT] ❌ Edge TTS仍有问题，需要进一步检查")
        print("[TIP] 请检查网络连接和SSL配置")
    
    return success

if __name__ == "__main__":
    main()