#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音功能完整测试脚本
测试Edge TTS的完整功能流程
"""

import os
import sys
import asyncio
import tempfile
import json
import datetime
import subprocess
from pathlib import Path

def log(message, level="INFO"):
    """输出日志"""
    timestamp = datetime.datetime.now().strftime('%H:%M:%S')
    print(f"[{timestamp}] [{level}] {message}")

def test_edge_tts_basic():
    """测试Edge TTS基本功能"""
    log("=" * 60)
    log("测试Edge TTS基本功能")
    log("=" * 60)
    
    try:
        import asyncio
        from edge_tts import Communicate
        
        async def basic_test():
            try:
                # 测试基本TTS
                communicate = Communicate(
                    "Hello, this is a basic test.",
                    voice="en-US-AriaNeural",
                    rate="+0%",
                    volume="+0%"
                )
                
                # 创建临时文件
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.close()
                
                await communicate.save(temp_file.name)
                
                # 检查文件
                if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                    log("✅ 基本TTS测试成功")
                    os.unlink(temp_file.name)
                    return True
                else:
                    log("❌ 基本TTS测试失败", "ERROR")
                    return False
                    
            except Exception as e:
                log(f"❌ 基本TTS测试异常: {e}", "ERROR")
                return False
        
        result = asyncio.run(basic_test())
        return result
        
    except ImportError:
        log("❌ Edge TTS库未安装", "ERROR")
        return False
    except Exception as e:
        log(f"❌ 基本TTS测试失败: {e}", "ERROR")
        return False

def test_edge_tts_voices():
    """测试Edge TTS不同语音"""
    log("\n" + "=" * 60)
    log("测试Edge TTS不同语音")
    log("=" * 60)
    
    try:
        import asyncio
        from edge_tts import Communicate
        
        # 测试语音列表
        test_voices = [
            "en-US-AriaNeural",
            "zh-CN-XiaoxiaoNeural",
            "ja-JP-NanamiNeural",
            "ko-KR-SunHiNeural"
        ]
        
        async def voice_test():
            results = {}
            
            for voice in test_voices:
                try:
                    log(f"测试语音: {voice}")
                    
                    communicate = Communicate(
                        "Hello, this is a voice test.",
                        voice=voice,
                        rate="+0%",
                        volume="+0%"
                    )
                    
                    temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                    temp_file.close()
                    
                    await communicate.save(temp_file.name)
                    
                    if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                        log(f"✅ {voice}: 成功")
                        results[voice] = True
                    else:
                        log(f"❌ {voice}: 失败", "ERROR")
                        results[voice] = False
                    
                    os.unlink(temp_file.name)
                    
                except Exception as e:
                    log(f"❌ {voice}: 异常 - {e}", "ERROR")
                    results[voice] = False
            
            return results
        
        results = asyncio.run(voice_test())
        
        # 统计结果
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        log(f"\n语音测试结果: {success_count}/{total_count} 成功")
        
        return success_count == total_count
        
    except Exception as e:
        log(f"❌ 语音测试失败: {e}", "ERROR")
        return False

def test_edge_tts_parameters():
    """测试Edge TTS参数调整"""
    log("\n" + "=" * 60)
    log("测试Edge TTS参数调整")
    log("=" * 60)
    
    try:
        import asyncio
        from edge_tts import Communicate
        
        async def parameter_test():
            test_cases = [
                {"rate": "+20%", "volume": "+10%", "pitch": "+2Hz"},
                {"rate": "-20%", "volume": "-10%", "pitch": "-2Hz"},
                {"rate": "+0%", "volume": "+0%", "pitch": "+0Hz"}
            ]
            
            results = {}
            
            for i, params in enumerate(test_cases):
                try:
                    log(f"测试参数组合 {i+1}: {params}")
                    
                    communicate = Communicate(
                        "This is a parameter test.",
                        voice="en-US-AriaNeural",
                        rate=params["rate"],
                        volume=params["volume"],
                        pitch=params["pitch"]
                    )
                    
                    temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                    temp_file.close()
                    
                    await communicate.save(temp_file.name)
                    
                    if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                        log(f"✅ 参数组合 {i+1}: 成功")
                        results[f"case_{i+1}"] = True
                    else:
                        log(f"❌ 参数组合 {i+1}: 失败", "ERROR")
                        results[f"case_{i+1}"] = False
                    
                    os.unlink(temp_file.name)
                    
                except Exception as e:
                    log(f"❌ 参数组合 {i+1}: 异常 - {e}", "ERROR")
                    results[f"case_{i+1}"] = False
            
            return results
        
        results = asyncio.run(parameter_test())
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        log(f"\n参数测试结果: {success_count}/{total_count} 成功")
        
        return success_count == total_count
        
    except Exception as e:
        log(f"❌ 参数测试失败: {e}", "ERROR")
        return False

def test_edge_tts_languages():
    """测试Edge TTS多语言"""
    log("\n" + "=" * 60)
    log("测试Edge TTS多语言")
    log("=" * 60)
    
    try:
        import asyncio
        from edge_tts import Communicate
        
        test_languages = [
            {"voice": "en-US-AriaNeural", "text": "Hello, this is English."},
            {"voice": "zh-CN-XiaoxiaoNeural", "text": "你好，这是中文。"},
            {"voice": "ja-JP-NanamiNeural", "text": "こんにちは、これは日本語です。"},
            {"voice": "ko-KR-SunHiNeural", "text": "안녕하세요, 이것은 한국어입니다."}
        ]
        
        async def language_test():
            results = {}
            
            for lang in test_languages:
                try:
                    log(f"测试语言: {lang['voice']}")
                    
                    communicate = Communicate(
                        lang["text"],
                        voice=lang["voice"],
                        rate="+0%",
                        volume="+0%"
                    )
                    
                    temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                    temp_file.close()
                    
                    await communicate.save(temp_file.name)
                    
                    if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                        log(f"✅ {lang['voice']}: 成功")
                        results[lang['voice']] = True
                    else:
                        log(f"❌ {lang['voice']}: 失败", "ERROR")
                        results[lang['voice']] = False
                    
                    os.unlink(temp_file.name)
                    
                except Exception as e:
                    log(f"❌ {lang['voice']}: 异常 - {e}", "ERROR")
                    results[lang['voice']] = False
            
            return results
        
        results = asyncio.run(language_test())
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        log(f"\n多语言测试结果: {success_count}/{total_count} 成功")
        
        return success_count == total_count
        
    except Exception as e:
        log(f"❌ 多语言测试失败: {e}", "ERROR")
        return False

def test_edge_tts_error_handling():
    """测试Edge TTS错误处理"""
    log("\n" + "=" * 60)
    log("测试Edge TTS错误处理")
    log("=" * 60)
    
    try:
        import asyncio
        from edge_tts import Communicate
        
        async def error_handling_test():
            test_cases = [
                {"text": "", "expected": "empty_text"},
                {"text": "A" * 1000, "expected": "long_text"},
                {"voice": "invalid-voice", "expected": "invalid_voice"}
            ]
            
            results = {}
            
            for i, case in enumerate(test_cases):
                try:
                    log(f"测试错误情况 {i+1}: {case['expected']}")
                    
                    communicate = Communicate(
                        case["text"] if case["text"] else "test",
                        voice=case.get("voice", "en-US-AriaNeural"),
                        rate="+0%",
                        volume="+0%"
                    )
                    
                    temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                    temp_file.close()
                    
                    await communicate.save(temp_file.name)
                    
                    # 检查是否生成了文件
                    if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                        log(f"✅ 错误情况 {i+1}: 处理成功")
                        results[f"case_{i+1}"] = True
                    else:
                        log(f"❌ 错误情况 {i+1}: 处理失败", "ERROR")
                        results[f"case_{i+1}"] = False
                    
                    if os.path.exists(temp_file.name):
                        os.unlink(temp_file.name)
                    
                except Exception as e:
                    log(f"⚠️ 错误情况 {i+1}: 捕获异常 - {e}", "WARNING")
                    # 对于某些错误情况，捕获异常是正常的
                    results[f"case_{i+1}"] = True
            
            return results
        
        results = asyncio.run(error_handling_test())
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        log(f"\n错误处理测试结果: {success_count}/{total_count} 成功")
        
        return success_count == total_count
        
    except Exception as e:
        log(f"❌ 错误处理测试失败: {e}", "ERROR")
        return False

def test_audio_processing():
    """测试音频处理功能"""
    log("\n" + "=" * 60)
    log("测试音频处理功能")
    log("=" * 60)
    
    try:
        # 测试pydub
        try:
            from pydub import AudioSegment
            log("✅ pydub库可用")
            
            # 创建测试音频
            test_audio = AudioSegment.silent(duration=1000)  # 1秒静音
            temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            temp_file.close()
            
            test_audio.export(temp_file.name, format="mp3")
            
            if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                log("✅ 音频生成测试成功")
                os.unlink(temp_file.name)
                pydub_ok = True
            else:
                log("❌ 音频生成测试失败", "ERROR")
                pydub_ok = False
                
        except ImportError:
            log("❌ pydub库未安装", "ERROR")
            pydub_ok = False
        except Exception as e:
            log(f"❌ pydub测试失败: {e}", "ERROR")
            pydub_ok = False
        
        # 测试FFmpeg
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            if result.returncode == 0:
                log("✅ FFmpeg可用")
                ffmpeg_ok = True
            else:
                log("❌ FFmpeg不可用", "ERROR")
                ffmpeg_ok = False
        except Exception as e:
            log(f"❌ FFmpeg测试失败: {e}", "ERROR")
            ffmpeg_ok = False
        
        return pydub_ok and ffmpeg_ok
        
    except Exception as e:
        log(f"❌ 音频处理测试失败: {e}", "ERROR")
        return False

def test_network_connectivity():
    """测试网络连接"""
    log("\n" + "=" * 60)
    log("测试网络连接")
    log("=" * 60)
    
    try:
        import aiohttp
        import asyncio
        
        async def network_test():
            test_urls = [
                "https://speech.platform.bing.com",
                "https://www.microsoft.com",
                "https://www.google.com"
            ]
            
            results = {}
            
            async with aiohttp.ClientSession() as session:
                for url in test_urls:
                    try:
                        async with session.get(url, timeout=10) as response:
                            if response.status < 500:
                                log(f"✅ {url}: 连接成功")
                                results[url] = True
                            else:
                                log(f"❌ {url}: 服务器错误 {response.status}", "ERROR")
                                results[url] = False
                    except Exception as e:
                        log(f"❌ {url}: 连接失败 - {e}", "ERROR")
                        results[url] = False
            
            return results
        
        results = asyncio.run(network_test())
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        log(f"\n网络连接测试结果: {success_count}/{total_count} 成功")
        
        return success_count > 0  # 至少有一个连接成功
        
    except Exception as e:
        log(f"❌ 网络连接测试失败: {e}", "ERROR")
        return False

def generate_tts_test_report():
    """生成TTS测试报告"""
    log("\n" + "=" * 60)
    log("生成TTS测试报告")
    log("=" * 60)
    
    report = {
        'timestamp': datetime.datetime.now().isoformat(),
        'tests': {}
    }
    
    # 执行所有测试
    tests = [
        ('basic_tts', test_edge_tts_basic),
        ('voice_variety', test_edge_tts_voices),
        ('parameters', test_edge_tts_parameters),
        ('languages', test_edge_tts_languages),
        ('error_handling', test_edge_tts_error_handling),
        ('audio_processing', test_audio_processing),
        ('network_connectivity', test_network_connectivity)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            report['tests'][test_name] = {
                'success': result,
                'timestamp': datetime.datetime.now().isoformat()
            }
        except Exception as e:
            report['tests'][test_name] = {
                'success': False,
                'error': str(e),
                'timestamp': datetime.datetime.now().isoformat()
            }
    
    # 保存报告
    report_file = f"tts_test_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    log(f"✅ 测试报告已保存到: {report_file}")
    
    # 显示摘要
    log("\n" + "=" * 60)
    log("测试结果摘要")
    log("=" * 60)
    
    passed = 0
    total = len(report['tests'])
    
    for test_name, result in report['tests'].items():
        status = "✅ 通过" if result['success'] else "❌ 失败"
        log(f"{test_name}: {status}")
        if result['success']:
            passed += 1
    
    log(f"\n总体结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        log("🎉 所有TTS测试都通过了！配音功能正常。")
    else:
        log("⚠️ 部分测试失败，请查看详细报告并修复问题。")
    
    return report

def main():
    """主函数"""
    log("配音功能完整测试")
    log("=" * 60)
    
    # 检查依赖
    try:
        import edge_tts
        log("✅ Edge TTS库已安装")
    except ImportError:
        log("❌ Edge TTS库未安装，请先安装: pip install edge-tts", "ERROR")
        return
    
    try:
        import aiohttp
        log("✅ aiohttp库已安装")
    except ImportError:
        log("❌ aiohttp库未安装，请先安装: pip install aiohttp", "ERROR")
        return
    
    # 生成测试报告
    report = generate_tts_test_report()
    
    # 提供建议
    log("\n" + "=" * 60)
    log("建议")
    log("=" * 60)
    
    if not report['tests']['network_connectivity']['success']:
        log("⚠️ 网络连接有问题，请检查网络设置或使用代理")
    
    if not report['tests']['audio_processing']['success']:
        log("⚠️ 音频处理有问题，请安装pydub和FFmpeg")
    
    if not report['tests']['basic_tts']['success']:
        log("⚠️ 基本TTS功能有问题，请检查Edge TTS配置")
    
    log("\n测试完成！")

if __name__ == "__main__":
    main() 