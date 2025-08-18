#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细的Edge TTS调试脚本
"""

import asyncio
import edge_tts
import aiohttp
import ssl
import certifi

async def test_edge_tts_debug():
    """详细调试Edge TTS"""
    print("=" * 60)
    print("🔧 详细调试Edge TTS")
    print("=" * 60)
    
    try:
        # 1. 测试VoicesManager
        print("1. 测试VoicesManager...")
        vm = edge_tts.VoicesManager()
        print(f"✓ 创建VoicesManager成功")
        print(f"✓ voices属性: {vm.voices}")
        print(f"✓ called_create: {vm.called_create}")
        
        # 2. 测试list_voices函数
        print("\n2. 测试list_voices函数...")
        try:
            voices = await edge_tts.voices.list_voices()
            print(f"✓ list_voices成功，返回 {len(voices)} 个语音")
            
            if voices:
                print("前3个语音:")
                for i, voice in enumerate(voices[:3]):
                    print(f"  - {voice.get('ShortName', 'Unknown')}: {voice.get('FriendlyName', 'Unknown')}")
        except Exception as e:
            print(f"❌ list_voices失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 3. 测试VoicesManager.create
        print("\n3. 测试VoicesManager.create...")
        try:
            vm_created = await vm.create()
            print(f"✓ create()成功")
            print(f"✓ voices数量: {len(vm_created.voices)}")
            print(f"✓ called_create: {vm_created.called_create}")
            
            if vm_created.voices:
                print("前3个语音:")
                for i, voice in enumerate(vm_created.voices[:3]):
                    print(f"  - {voice.get('ShortName', 'Unknown')}: {voice.get('FriendlyName', 'Unknown')}")
        except Exception as e:
            print(f"❌ create()失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 4. 测试Communicate
        print("\n4. 测试Communicate...")
        test_text = "这是一个测试文本。"
        voice = "zh-CN-XiaoxiaoNeural"
        
        communicate = edge_tts.Communicate(test_text, voice)
        print(f"✓ 创建Communicate对象成功")
        print(f"✓ 文本: {test_text}")
        print(f"✓ 语音: {voice}")
        
        # 5. 测试保存功能
        print("\n5. 测试保存功能...")
        output_file = "test_debug.mp3"
        await communicate.save(output_file)
        print(f"✓ 保存成功: {output_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_edge_tts_debug())
