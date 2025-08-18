#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge TTS官方库的脚本
检查官方库是否正常工作
"""

import asyncio
import os
import sys
from pathlib import Path

def test_edge_tts_import():
    """测试edge-tts导入"""
    print("=" * 60)
    print("🔧 Edge TTS官方库导入测试")
    print("=" * 60)
    
    try:
        import edge_tts
        print(f"✓ edge-tts版本: {edge_tts.__version__}")
        print(f"✓ edge-tts路径: {edge_tts.__file__}")
        
        from edge_tts import Communicate, VoicesManager
        print("✓ Communicate类导入成功")
        print("✓ VoicesManager类导入成功")
        
        return True
    except Exception as e:
        print(f"❌ edge-tts导入失败: {e}")
        return False

def test_edge_tts_voices():
    """测试获取语音列表"""
    print("\n" + "=" * 60)
    print("🎭 Edge TTS语音列表测试")
    print("=" * 60)
    
    try:
        from edge_tts import VoicesManager
        
        # 创建语音管理器
        vm = VoicesManager()
        
        # 获取所有语音
        voices = vm.voices
        print(f"✓ 获取到 {len(voices)} 个语音")
        
        # 显示前几个语音
        for i, voice in enumerate(voices[:5]):
            print(f"  - {voice['ShortName']}: {voice['FriendlyName']} ({voice['Locale']})")
        
        # 查找中文语音
        chinese_voices = [v for v in voices if 'zh' in v['Locale'].lower()]
        print(f"✓ 找到 {len(chinese_voices)} 个中文语音")
        
        for voice in chinese_voices[:3]:
            print(f"  - {voice['ShortName']}: {voice['FriendlyName']} ({voice['Locale']})")
        
        return True, voices
    except Exception as e:
        print(f"❌ 获取语音列表失败: {e}")
        import traceback
        traceback.print_exc()
        return False, None

async def test_edge_tts_communication():
    """测试Edge TTS通信"""
    print("\n" + "=" * 60)
    print("🌐 Edge TTS通信测试")
    print("=" * 60)
    
    try:
        from edge_tts import Communicate
        
        # 测试文本
        test_text = "这是一个测试文本，用于验证Edge TTS功能。"
        voice = "zh-CN-XiaoxiaoNeural"
        
        print(f"✓ 测试文本: {test_text}")
        print(f"✓ 使用语音: {voice}")
        
        # 创建通信对象
        communicate = Communicate(test_text, voice)
        
        # 获取SSML
        ssml = communicate.ssml
        print(f"✓ SSML生成成功，长度: {len(ssml)}")
        
        # 获取音频数据
        print("✓ 开始获取音频数据...")
        audio_data = await communicate.get_audio()
        
        if audio_data:
            print(f"✓ 音频数据获取成功，大小: {len(audio_data)} bytes")
            
            # 保存音频文件
            output_file = "test_edge_tts_official.mp3"
            with open(output_file, "wb") as f:
                f.write(audio_data)
            
            print(f"✓ 音频文件保存成功: {output_file}")
            return True
        else:
            print("❌ 音频数据获取失败")
            return False
            
    except Exception as e:
        print(f"❌ Edge TTS通信测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_edge_tts_save():
    """测试Edge TTS保存功能"""
    print("\n" + "=" * 60)
    print("💾 Edge TTS保存功能测试")
    print("=" * 60)
    
    try:
        from edge_tts import Communicate
        
        # 测试文本
        test_text = "第二个测试文本，继续验证功能。"
        voice = "zh-CN-XiaoxiaoNeural"
        
        print(f"✓ 测试文本: {test_text}")
        print(f"✓ 使用语音: {voice}")
        
        # 创建通信对象
        communicate = Communicate(test_text, voice)
        
        # 直接保存到文件
        output_file = "test_edge_tts_save.mp3"
        print(f"✓ 开始保存到文件: {output_file}")
        
        await communicate.save(output_file)
        
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"✓ 文件保存成功: {output_file} ({file_size} bytes)")
            return True
        else:
            print("❌ 文件保存失败")
            return False
            
    except Exception as e:
        print(f"❌ Edge TTS保存功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_edge_tts_proxy():
    """测试Edge TTS代理功能"""
    print("\n" + "=" * 60)
    print("🌐 Edge TTS代理功能测试")
    print("=" * 60)
    
    try:
        from edge_tts import Communicate
        
        # 测试文本
        test_text = "测试代理功能的文本。"
        voice = "zh-CN-XiaoxiaoNeural"
        
        print(f"✓ 测试文本: {test_text}")
        print(f"✓ 使用语音: {voice}")
        
        # 测试无代理
        print("1. 测试无代理...")
        communicate_no_proxy = Communicate(test_text, voice)
        audio_data_no_proxy = await communicate_no_proxy.get_audio()
        
        if audio_data_no_proxy:
            print("✓ 无代理模式成功")
        else:
            print("❌ 无代理模式失败")
        
        # 测试有代理（如果环境变量中有代理）
        proxy = os.environ.get('HTTP_PROXY') or os.environ.get('HTTPS_PROXY')
        if proxy:
            print(f"2. 测试代理: {proxy}")
            communicate_with_proxy = Communicate(test_text, voice, proxy=proxy)
            audio_data_with_proxy = await communicate_with_proxy.get_audio()
            
            if audio_data_with_proxy:
                print("✓ 代理模式成功")
            else:
                print("❌ 代理模式失败")
        else:
            print("2. 跳过代理测试（环境变量中无代理）")
        
        return True
        
    except Exception as e:
        print(f"❌ Edge TTS代理功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("🎬 Edge TTS官方库功能测试")
    print("=" * 60)
    print("此脚本将测试Edge TTS官方库的各项功能：")
    print("1. 库导入测试")
    print("2. 语音列表获取")
    print("3. 通信功能测试")
    print("4. 保存功能测试")
    print("5. 代理功能测试")
    print("=" * 60)
    
    try:
        # 运行所有测试
        success1 = test_edge_tts_import()
        if not success1:
            print("❌ 库导入失败，无法继续测试")
            return
        
        success2, voices = test_edge_tts_voices()
        success3 = await test_edge_tts_communication()
        success4 = await test_edge_tts_save()
        success5 = await test_edge_tts_proxy()
        
        print("\n" + "=" * 60)
        print("📋 测试总结:")
        print(f"   - 库导入测试: {'✓' if success1 else '❌'}")
        print(f"   - 语音列表获取: {'✓' if success2 else '❌'}")
        print(f"   - 通信功能测试: {'✓' if success3 else '❌'}")
        print(f"   - 保存功能测试: {'✓' if success4 else '❌'}")
        print(f"   - 代理功能测试: {'✓' if success5 else '❌'}")
        
        if all([success1, success2, success3, success4, success5]):
            print("\n🎉 所有Edge TTS官方库功能测试通过！")
            print("官方库工作正常，问题可能在于我们的实现。")
        else:
            print("\n❌ 部分Edge TTS官方库功能测试失败")
            print("问题可能在于官方库本身或网络环境。")
            
    except KeyboardInterrupt:
        print("\n⚠ 测试被用户中断")
    except Exception as e:
        print(f"\n💥 测试过程中发生未预期的错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
