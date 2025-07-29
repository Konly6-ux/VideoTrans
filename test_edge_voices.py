#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge TTS可用的日语配音角色
"""

import asyncio
import sys
import json

try:
    import edge_tts
    print("[OK] Edge TTS库导入成功")
except ImportError:
    print("[ERROR] Edge TTS库未安装，请运行: pip install edge-tts")
    sys.exit(1)

async def test_japanese_voices():
    """测试所有可用的日语配音角色"""
    try:
        # 设置Windows事件循环策略
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        print("[SEARCH] 正在获取Edge TTS所有可用角色...")
        voices = await edge_tts.list_voices()
        
        # 筛选日语角色
        ja_voices = [v for v in voices if v['ShortName'].startswith('ja-JP')]
        
        print(f"\n[OK] 找到 {len(ja_voices)} 个可用的日语配音角色:\n")
        
        # 按性别分组显示
        male_voices = []
        female_voices = []
        
        for voice in ja_voices:
            short_name = voice['ShortName']
            friendly_name = voice.get('FriendlyName', '')
            gender = voice.get('Gender', 'Unknown')
            
            voice_info = {
                'short_name': short_name,
                'friendly_name': friendly_name,
                'gender': gender,
                'locale': voice.get('Locale', 'ja-JP')
            }
            
            if gender == 'Male':
                male_voices.append(voice_info)
            else:
                female_voices.append(voice_info)
        
        # 显示女性角色
        print("👩 女性角色:")
        for i, voice in enumerate(female_voices, 1):
            print(f"  {i}. {voice['short_name']} - {voice['friendly_name']}")
        
        print()
        
        # 显示男性角色
        print("👨 男性角色:")
        for i, voice in enumerate(male_voices, 1):
            print(f"  {i}. {voice['short_name']} - {voice['friendly_name']}")
        
        # 保存到JSON文件
        all_voices = {
            'female': female_voices,
            'male': male_voices,
            'total_count': len(ja_voices)
        }
        
        with open('available_japanese_voices.json', 'w', encoding='utf-8') as f:
            json.dump(all_voices, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 角色信息已保存到 available_japanese_voices.json")
        print(f"[STATS] 总计: {len(female_voices)} 个女性角色, {len(male_voices)} 个男性角色")
        
        return all_voices
        
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        return None

async def test_voice_synthesis(voice_name: str):
    """测试指定角色的语音合成"""
    try:
        test_text = "こんにちは、私は日本語の音声合成テストです。"
        print(f"[MICROPHONE] 测试角色 {voice_name} 语音合成...")
        
        communicate = edge_tts.Communicate(test_text, voice_name)
        
        output_file = f"test_{voice_name.replace('-', '_')}.mp3"
        await communicate.save(output_file)
        
        print(f"[OK] {voice_name} 语音合成成功，保存为 {output_file}")
        return True
        
    except Exception as e:
        print(f"[ERROR] {voice_name} 语音合成失败: {e}")
        return False

async def main():
    """主函数"""
    print("[START] 开始测试Edge TTS日语配音角色\n")
    
    # 获取所有可用角色
    voices_data = await test_japanese_voices()
    
    if voices_data and voices_data['total_count'] > 0:
        print("\n[AIM] 开始测试部分角色的语音合成功能...")
        
        # 测试前3个女性角色和前3个男性角色
        test_voices = []
        
        if voices_data['female']:
            test_voices.extend(voices_data['female'][:3])
        
        if voices_data['male']:
            test_voices.extend(voices_data['male'][:3])
        
        success_count = 0
        for voice in test_voices:
            if await test_voice_synthesis(voice['short_name']):
                success_count += 1
        
        print(f"\n[OK] 语音合成测试完成: {success_count}/{len(test_voices)} 个角色测试成功")
        
        if success_count == len(test_voices):
            print("[SUCCESS] 所有测试角色都可以正常使用！")
        else:
            print("[WARN] 部分角色可能存在问题，请检查网络连接")
    
    else:
        print("[ERROR] 无法获取可用的日语配音角色")

if __name__ == "__main__":
    asyncio.run(main()) 