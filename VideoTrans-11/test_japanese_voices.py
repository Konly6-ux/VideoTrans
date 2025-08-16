#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新后的日语配音角色可用性
"""

import asyncio
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import edge_tts
    print("[OK] Edge TTS库导入成功")
except ImportError:
    print("[ERROR] Edge TTS库未安装，请运行: pip install edge-tts")
    sys.exit(1)

# 更新后的日语角色列表
JAPANESE_VOICES = [
    # 女性角色
    "ja-JP-NanamiNeural",      # 七海 (Neural)
    "ja-JP-AoiNeural",         # 碧衣 (Neural) 
    "ja-JP-ShioriNeural",      # 志織 (Neural)
    "ja-JP-MayukiNeural",      # 真夕 (Neural)
    "ja-JP-AyumiNeural",       # 歩美 (Standard)
    "ja-JP-HarukaNeural",      # 春香 (Standard)
    "ja-JP-AyaNeural",         # 彩 (Neural)
    "ja-JP-MaiNeural",         # 舞 (Neural)
    # 男性角色
    "ja-JP-KeitaNeural",       # 圭太 (Neural)
    "ja-JP-NaokiNeural",       # 直紀 (Neural)
    "ja-JP-DaichiNeural",      # 大智 (Neural)
    "ja-JP-IchiroNeural",      # 一郎 (Standard)
    "ja-JP-MasaruNeural"       # 将 (Neural)
]

async def test_single_voice(voice_name: str, test_text: str = "こんにちは、音声テストです。"):
    """测试单个配音角色"""
    try:
        print(f"[MICROPHONE] 测试角色: {voice_name}")
        
        # 创建语音合成对象
        communicate = edge_tts.Communicate(test_text, voice_name)
        
        # 生成音频文件（用于验证）
        output_file = f"test_output/{voice_name.replace('-', '_')}.mp3"
        os.makedirs("test_output", exist_ok=True)
        
        await communicate.save(output_file)
        
        # 检查文件是否成功生成
        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            print(f"   [OK] {voice_name} 可用 (文件大小: {os.path.getsize(output_file)} bytes)")
            return True
        else:
            print(f"   [ERROR] {voice_name} 生成文件失败")
            return False
            
    except Exception as e:
        print(f"   [ERROR] {voice_name} 测试失败: {e}")
        return False

async def test_all_japanese_voices():
    """测试所有日语配音角色"""
    print("[START] 开始测试所有日语配音角色\n")
    
    # 设置Windows事件循环策略
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    # 测试文本
    test_texts = [
        "こんにちは、私は日本語の音声合成テストです。",
        "今日は良い天気ですね。",
        "音声品質をテストしています。"
    ]
    
    available_voices = []
    failed_voices = []
    
    print(f"[STATS] 总共需要测试 {len(JAPANESE_VOICES)} 个配音角色\n")
    
    for i, voice_name in enumerate(JAPANESE_VOICES, 1):
        print(f"[{i}/{len(JAPANESE_VOICES)}] ", end="")
        
        # 使用第一个测试文本进行测试
        if await test_single_voice(voice_name, test_texts[0]):
            available_voices.append(voice_name)
        else:
            failed_voices.append(voice_name)
    
    # 显示测试结果
    print(f"\n[STATS] 测试结果总结:")
    print(f"[OK] 可用角色: {len(available_voices)}/{len(JAPANESE_VOICES)}")
    print(f"[ERROR] 失败角色: {len(failed_voices)}/{len(JAPANESE_VOICES)}")
    
    if available_voices:
        print(f"\n[OK] 以下角色可正常使用:")
        for voice in available_voices:
            print(f"   - {voice}")
    
    if failed_voices:
        print(f"\n[ERROR] 以下角色无法使用:")
        for voice in failed_voices:
            print(f"   - {voice}")
    
    # 生成可用角色配置
    if available_voices:
        print(f"\n[CONFIG] 可用的日语角色配置 (共{len(available_voices)}个):")
        print('"日语": [')
        for voice in available_voices:
            print(f'    "{voice}",')
        print('],')
    
    return available_voices, failed_voices

async def get_official_voices():
    """从Edge TTS官方API获取日语角色"""
    try:
        print("[SEARCH] 从Edge TTS官方API获取日语角色列表...")
        voices = await edge_tts.list_voices()
        
        ja_voices = [v for v in voices if v['ShortName'].startswith('ja-JP')]
        
        print(f"📡 官方API返回 {len(ja_voices)} 个日语角色:")
        for voice in ja_voices:
            gender = voice.get('Gender', 'Unknown')
            friendly_name = voice.get('FriendlyName', '')
            print(f"   {voice['ShortName']} - {friendly_name} ({gender})")
        
        official_voice_names = [v['ShortName'] for v in ja_voices]
        
        # 检查我们配置的角色中哪些在官方列表中
        configured_but_missing = []
        for voice in JAPANESE_VOICES:
            if voice not in official_voice_names:
                configured_but_missing.append(voice)
        
        if configured_but_missing:
            print(f"\n[WARN] 以下配置的角色在官方API中未找到:")
            for voice in configured_but_missing:
                print(f"   - {voice}")
        
        return official_voice_names
        
    except Exception as e:
        print(f"[ERROR] 获取官方角色列表失败: {e}")
        return []

async def main():
    """主函数"""
    print("[AIM] 日语配音角色可用性测试工具\n")
    
    # 首先获取官方角色列表
    official_voices = await get_official_voices()
    
    print(f"\n{'='*60}")
    
    # 测试配置的角色
    available_voices, failed_voices = await test_all_japanese_voices()
    
    # 清理测试文件
    try:
        if os.path.exists("test_output"):
            import shutil
            shutil.rmtree("test_output")
            print(f"\n🧹 已清理测试文件")
    except:
        pass
    
    # 最终建议
    if len(available_voices) >= 8:  # 至少8个可用角色
        print(f"\n[SUCCESS] 测试成功！有 {len(available_voices)} 个日语配音角色可用")
        print("[OK] 配音角色配置已优化，用户现在可以使用更多角色选择")
    else:
        print(f"\n[WARN] 只有 {len(available_voices)} 个角色可用，可能需要进一步优化")

if __name__ == "__main__":
    asyncio.run(main()) 