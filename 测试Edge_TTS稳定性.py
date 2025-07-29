#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS稳定性测试脚本
测试修复后的Edge TTS是否更稳定
"""

import asyncio
import os
import sys
import time
from pathlib import Path

def test_edge_tts_stability():
    """测试Edge TTS稳定性"""
    print("=" * 60)
    print("Edge TTS稳定性测试")
    print("=" * 60)
    
    # 添加项目路径
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    
    try:
        # 导入必要的模块
        from videotrans.configure import config
        from videotrans.tts._edgetts import EdgeTTS, BuiltinEdgeTTS
        
        print("✅ 模块导入成功")
        
        # 测试文本
        test_texts = [
            "Hello, this is a test of Edge TTS stability.",
            "这是一个中文测试，检查多语言支持。",
            "こんにちは、これは日本語のテストです。",
            "안녕하세요, 이것은 한국어 테스트입니다.",
            "Bonjour, ceci est un test en français."
        ]
        
        # 测试语音
        test_voices = [
            "en-US-JennyNeural",
            "zh-CN-XiaoxiaoNeural", 
            "ja-JP-NanamiNeural",
            "ko-KR-SunHiNeural",
            "fr-FR-DeniseNeural"
        ]
        
        print(f"\n📋 测试配置:")
        print(f"   测试文本数量: {len(test_texts)}")
        print(f"   测试语音数量: {len(test_voices)}")
        print(f"   总测试次数: {len(test_texts) * len(test_voices)}")
        
        # 创建输出目录
        output_dir = Path("test_output/edge_tts_stability")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        success_count = 0
        error_count = 0
        start_time = time.time()
        
        print(f"\n🚀 开始稳定性测试...")
        print(f"   输出目录: {output_dir}")
        
        for i, (text, voice) in enumerate(zip(test_texts, test_voices)):
            print(f"\n[{i+1}/{len(test_texts)}] 测试语音: {voice}")
            print(f"   文本: {text[:50]}...")
            
            # 生成输出文件名
            output_file = output_dir / f"test_{i+1}_{voice.replace('-', '_')}.mp3"
            
            try:
                # 测试增强版内置实现
                print("   🔧 测试增强版内置实现...")
                builtin_tts = BuiltinEdgeTTS(
                    voice=voice,
                    rate="+0%",
                    volume="+0%",
                    pitch="+0Hz"
                )
                
                # 运行异步测试
                async def test_synthesis():
                    return await builtin_tts.synthesize(text, str(output_file))
                
                success = asyncio.run(test_synthesis())
                
                if success and output_file.exists():
                    file_size = output_file.stat().st_size
                    print(f"   ✅ 成功: {output_file.name} ({file_size} bytes)")
                    success_count += 1
                else:
                    print(f"   ❌ 失败: 合成未成功或文件不存在")
                    error_count += 1
                    
            except Exception as e:
                print(f"   ❌ 错误: {e}")
                error_count += 1
            
            # 添加延时避免请求过于频繁
            time.sleep(1)
        
        # 计算测试结果
        total_tests = len(test_texts)
        success_rate = success_count / total_tests * 100
        elapsed_time = time.time() - start_time
        
        print(f"\n" + "=" * 60)
        print("📊 测试结果")
        print("=" * 60)
        print(f"   总测试次数: {total_tests}")
        print(f"   成功次数: {success_count}")
        print(f"   失败次数: {error_count}")
        print(f"   成功率: {success_rate:.1f}%")
        print(f"   测试耗时: {elapsed_time:.1f}秒")
        
        if success_rate >= 80:
            print(f"\n🎉 测试通过！Edge TTS稳定性良好")
        elif success_rate >= 60:
            print(f"\n⚠️ 测试基本通过，但仍有改进空间")
        else:
            print(f"\n❌ 测试失败，需要进一步优化")
        
        return success_rate >= 60
        
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        print("请确保在正确的目录中运行此脚本")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_enhancements():
    """测试增强功能"""
    print("\n" + "=" * 60)
    print("增强功能测试")
    print("=" * 60)
    
    try:
        from videotrans.tts._edgetts import BuiltinEdgeTTS
        
        # 测试多个API端点
        tts = BuiltinEdgeTTS("en-US-JennyNeural")
        print(f"✅ 多个API端点: {len(tts.api_endpoints)} 个")
        
        # 测试多个User-Agent
        print(f"✅ 多个User-Agent: {len(tts.user_agents)} 个")
        
        # 测试错误率控制
        from videotrans.tts._edgetts import EdgeTTS
        edge_tts = EdgeTTS()
        print(f"✅ 错误率控制: 最大允许 {edge_tts.max_error_ratio:.1%}")
        
        print("\n🎉 所有增强功能正常")
        return True
        
    except Exception as e:
        print(f"❌ 增强功能测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Edge TTS稳定性测试工具")
    print("=" * 60)
    
    # 测试增强功能
    if test_enhancements():
        # 测试稳定性
        if test_edge_tts_stability():
            print("\n🎉 所有测试通过！Edge TTS修复成功")
        else:
            print("\n❌ 稳定性测试失败，需要进一步优化")
    else:
        print("\n❌ 增强功能测试失败")
    
    print("\n按回车键退出...")
    input() 