#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 端到端功能测试
验证核弹级代理清除后的完整TTS功能
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_edge_tts_direct():
    """直接测试Edge TTS库"""
    print("=== 直接Edge TTS库测试 ===")
    
    try:
        import edge_tts
        
        # 测试语音列表获取
        voices = await edge_tts.list_voices()
        japanese_voices = [v for v in voices if 'ja-JP' in v['ShortName']]
        
        if japanese_voices:
            test_voice = japanese_voices[0]['ShortName']
            print(f"✅ 找到日语语音: {test_voice}")
            
            # 测试TTS合成
            communicate = edge_tts.Communicate(
                "テスト音声", 
                test_voice,
                proxy=None  # 确保不使用代理
            )
            
            output_file = "test_output/direct_test.mp3"
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            
            await communicate.save(output_file)
            
            if Path(output_file).exists() and Path(output_file).stat().st_size > 100:
                print(f"✅ 直接TTS测试成功: {output_file}")
                return True
            else:
                print("❌ 直接TTS测试失败: 文件无效")
                return False
        else:
            print("❌ 未找到日语语音")
            return False
            
    except Exception as e:
        print(f"❌ 直接TTS测试失败: {e}")
        return False

async def test_edge_tts_via_app():
    """通过应用路径测试Edge TTS"""
    print("\n=== 应用路径Edge TTS测试 ===")
    
    try:
        from videotrans.tts.__init__ import run, EDGE_TTS
        
        # 创建测试队列
        queue = [{
            'role': 'ja-JP-NanamiNeural',
            'text': 'テスト音声（アプリ経由）',
            'filename': 'test_output/app_test',
            'tts_type': EDGE_TTS,
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
        }]
        
        # 设置应用状态
        from videotrans.configure import config
        config.current_status = 'ing'
        config.box_tts = 'ing'
        
        # 强制清除代理环境
        for key in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']:
            os.environ.pop(key, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        print("开始应用路径TTS测试...")
        
        # 调用应用TTS
        run(queue_tts=queue, language='ja', inst=None, uuid='test_app', play=False, is_test=False)
        
        # 检查输出文件
        mp3_file = "test_output/app_test.mp3"
        wav_file = "test_output/app_test.wav"
        
        if Path(mp3_file).exists() and Path(mp3_file).stat().st_size > 100:
            print(f"✅ 应用路径TTS测试成功: {mp3_file}")
            if Path(wav_file).exists():
                print(f"✅ WAV转换成功: {wav_file}")
            return True
        else:
            print("❌ 应用路径TTS测试失败: 文件无效")
            return False
            
    except Exception as e:
        print(f"❌ 应用路径TTS测试失败: {e}")
        return False

async def test_edge_tts_safe_mode():
    """测试安全模式Edge TTS"""
    print("\n=== 安全模式Edge TTS测试 ===")
    
    try:
        from videotrans.tts.__init__ import run, EDGE_TTS_SAFE
        
        # 创建测试队列
        queue = [{
            'role': 'ja-JP-NanamiNeural',
            'text': 'テスト音声（安全モード）',
            'filename': 'test_output/safe_test',
            'tts_type': EDGE_TTS_SAFE,
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
        }]
        
        # 设置应用状态
        from videotrans.configure import config
        config.current_status = 'ing'
        config.box_tts = 'ing'
        
        # 强制清除代理环境
        for key in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']:
            os.environ.pop(key, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        print("开始安全模式TTS测试...")
        
        # 调用安全模式TTS
        run(queue_tts=queue, language='ja', inst=None, uuid='test_safe', play=False, is_test=False)
        
        # 检查输出文件
        mp3_file = "test_output/safe_test.mp3"
        wav_file = "test_output/safe_test.wav"
        
        if Path(mp3_file).exists() and Path(mp3_file).stat().st_size > 100:
            print(f"✅ 安全模式TTS测试成功: {mp3_file}")
            if Path(wav_file).exists():
                print(f"✅ WAV转换成功: {wav_file}")
            return True
        else:
            print("❌ 安全模式TTS测试失败: 文件无效")
            return False
            
    except Exception as e:
        print(f"❌ 安全模式TTS测试失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🚀 Edge TTS 端到端功能测试")
    print("=" * 60)
    
    # 创建测试目录
    test_dir = Path('test_output')
    test_dir.mkdir(exist_ok=True)
    
    # 强制清除所有代理环境
    print("清除代理环境...")
    for key in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']:
        os.environ.pop(key, None)
    os.environ['NO_PROXY'] = '*'
    os.environ['no_proxy'] = '*'
    
    results = []
    
    # 1. 直接库测试
    result1 = await test_edge_tts_direct()
    results.append(("直接库测试", result1))
    
    # 2. 应用路径测试
    result2 = await test_edge_tts_via_app()
    results.append(("应用路径测试", result2))
    
    # 3. 安全模式测试
    result3 = await test_edge_tts_safe_mode()
    results.append(("安全模式测试", result3))
    
    # 输出结果
    print("\n" + "=" * 60)
    print("测试结果汇总:")
    for test_name, result in results:
        status = "✅ 成功" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    print(f"\n总体结果: {success_count}/{total_count} 测试通过")
    
    if success_count == total_count:
        print("🎉 所有测试通过！Edge TTS功能正常")
    else:
        print("⚠️  部分测试失败，需要进一步排查")
    
    return success_count == total_count

if __name__ == '__main__':
    asyncio.run(main())
