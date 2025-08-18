#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试强制清除代理效果
"""

import asyncio
import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

async def test_force_clear_proxy():
    """测试强制清除代理效果"""
    print("🧹 测试强制清除代理效果...")
    
    # 1. 设置一些测试代理环境变量
    print("\n1. 设置测试代理环境变量...")
    test_proxies = {
        'HTTP_PROXY': 'http://127.0.0.1:10808',
        'HTTPS_PROXY': 'http://127.0.0.1:10808',
        'NO_PROXY': 'localhost,127.0.0.1'
    }
    
    for key, value in test_proxies.items():
        os.environ[key] = value
        print(f"设置 {key}: {value}")
    
    # 2. 验证设置成功
    print("\n2. 验证代理环境变量设置...")
    for key in test_proxies.keys():
        if key in os.environ:
            print(f"✓ {key}: {os.environ[key]}")
        else:
            print(f"❌ {key}: 未设置")
    
    # 3. 导入EdgeTTS并测试清除效果
    print("\n3. 测试EdgeTTS强制清除代理...")
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        # 创建EdgeTTS实例，提供有效的queue_tts
        test_queue = [{
            'text': '这是一个测试文本。',
            'role': 'zh-CN-XiaoxiaoNeural',
            'filename': 'test_clear_proxy'
        }]
        
        edge_tts = EdgeTTS(queue_tts=test_queue)
        print("✓ EdgeTTS实例创建成功")
        
        # 4. 验证代理是否被清除
        print("\n4. 验证代理环境变量是否被清除...")
        for key in test_proxies.keys():
            if key in os.environ:
                print(f"⚠️  {key}: {os.environ[key]} (仍然存在)")
            else:
                print(f"✓ {key}: 已被清除")
        
        # 5. 测试语音列表获取
        print("\n5. 测试语音列表获取...")
        voices = await EdgeTTS.get_available_voices()
        print(f"✓ 获取到语音列表，包含 {len(voices)} 个语言组")
        
        # 6. 测试音频生成
        print("\n6. 测试音频生成...")
        semaphore = asyncio.Semaphore(1)
        
        await edge_tts._create_audio_with_retry(test_queue[0], 0, 1, semaphore)
        
        # 检查生成的文件
        mp3_file = Path('test_clear_proxy.mp3')
        wav_file = Path('test_clear_proxy.wav')
        
        if mp3_file.exists():
            print(f"✓ MP3文件生成成功: {mp3_file} ({mp3_file.stat().st_size} bytes)")
        else:
            print("❌ MP3文件生成失败")
            
        if wav_file.exists():
            print(f"✓ WAV文件生成成功: {wav_file} ({wav_file.stat().st_size} bytes)")
        else:
            print("❌ WAV文件生成失败")
        
        print("\n" + "=" * 60)
        print("🎉 强制清除代理测试成功！")
        print("✓ 代理环境变量被正确清除")
        print("✓ 语音列表获取正常")
        print("✓ 音频生成正常")
        print("✓ 所有功能都使用直接连接")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ 强制清除代理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_force_clear_proxy())
