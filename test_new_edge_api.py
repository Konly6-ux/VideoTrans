#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新版本edge-tts API的脚本
"""

import asyncio
import edge_tts

async def test_new_api():
    """测试新版本API"""
    print("=" * 60)
    print("🔧 测试新版本edge-tts API")
    print("=" * 60)
    
    try:
        # 测试VoicesManager
        print("1. 测试VoicesManager...")
        vm = edge_tts.VoicesManager()
        
        # 尝试直接访问voices属性
        print("1.1 直接访问voices属性...")
        if hasattr(vm, 'voices'):
            voices = vm.voices
            print(f"✓ voices属性类型: {type(voices)}")
            print(f"✓ voices属性内容: {voices}")
            
            if hasattr(voices, '__len__'):
                print(f"✓ 获取到 {len(voices)} 个语音")
            else:
                print("✓ voices属性没有长度属性")
        else:
            print("❌ 没有voices属性")
        
        # 尝试使用create方法
        print("\n1.2 使用create方法...")
        try:
            voices_created = await vm.create()
            print(f"✓ create()返回类型: {type(voices_created)}")
            print(f"✓ create()返回内容: {voices_created}")
        except Exception as e:
            print(f"❌ create()方法失败: {e}")
        
        # 测试Communicate
        print("\n2. 测试Communicate...")
        test_text = "这是一个测试文本。"
        voice = "zh-CN-XiaoxiaoNeural"
        
        communicate = edge_tts.Communicate(test_text, voice)
        print(f"✓ 创建Communicate对象成功")
        print(f"✓ 文本: {test_text}")
        print(f"✓ 语音: {voice}")
        
        # 测试保存功能
        print("\n3. 测试保存功能...")
        output_file = "test_new_api.mp3"
        await communicate.save(output_file)
        print(f"✓ 保存成功: {output_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_new_api())
