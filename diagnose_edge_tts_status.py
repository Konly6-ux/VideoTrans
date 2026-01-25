#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断 Edge TTS 当前状态
"""

import sys
import asyncio
import tempfile
import os

def diagnose_edge_tts():
    """诊断 Edge TTS 状态"""
    print("=" * 80)
    print("Edge TTS 状态诊断")
    print("=" * 80)
    print()
    
    # 1. 检查是否安装
    print("[1/5] 检查 edge-tts 是否安装...")
    try:
        import edge_tts
        print(f"✅ 已安装 edge-tts")
        print(f"   版本: {edge_tts.__version__}")
        print(f"   路径: {edge_tts.__file__}")
    except ImportError as e:
        print(f"❌ 未安装 edge-tts: {e}")
        return False
    print()
    
    # 2. 检查模块内容
    print("[2/5] 检查 edge-tts 模块内容...")
    try:
        print(f"   Communicate 类: {hasattr(edge_tts, 'Communicate')}")
        print(f"   VoicesManager 类: {hasattr(edge_tts, 'VoicesManager')}")
    except Exception as e:
        print(f"⚠️ 检查模块内容失败: {e}")
    print()
    
    # 3. 测试语音列表
    print("[3/5] 测试获取语音列表...")
    async def test_voices():
        try:
            voices = await edge_tts.VoicesManager.create()
            voice_list = voices.voices
            print(f"✅ 成功获取 {len(voice_list)} 个语音")
            return True
        except Exception as e:
            print(f"❌ 获取语音列表失败: {e}")
            return False
    
    try:
        voices_ok = asyncio.run(test_voices())
    except Exception as e:
        print(f"❌ 测试语音列表异常: {e}")
        voices_ok = False
    print()
    
    # 4. 测试语音合成
    print("[4/5] 测试语音合成...")
    async def test_synthesis():
        try:
            communicate = edge_tts.Communicate("Hello, this is a test.", voice="en-US-AriaNeural")
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                temp_file = f.name
            
            try:
                await asyncio.wait_for(communicate.save(temp_file), timeout=15)
                
                if os.path.exists(temp_file):
                    file_size = os.path.getsize(temp_file)
                    print(f"✅ 语音合成成功")
                    print(f"   文件大小: {file_size} 字节")
                    
                    if file_size > 100:
                        print(f"   状态: 正常")
                        return True
                    else:
                        print(f"   状态: 文件太小，可能失败")
                        return False
                else:
                    print(f"❌ 文件未生成")
                    return False
            finally:
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        except asyncio.TimeoutError:
            print(f"❌ 语音合成超时（15秒）")
            return False
        except Exception as e:
            error_msg = str(e)
            print(f"❌ 语音合成失败: {error_msg}")
            
            # 详细分析错误
            if "403" in error_msg:
                print(f"   错误类型: 403 Forbidden")
                print(f"   可能原因: Edge TTS 服务拒绝访问")
                print(f"   建议: 这是 Microsoft 服务端的问题，需要等待修复")
            elif "503" in error_msg:
                print(f"   错误类型: 503 Service Unavailable")
                print(f"   可能原因: 服务暂时不可用或限流")
            elif "timeout" in error_msg.lower():
                print(f"   错误类型: 超时")
                print(f"   可能原因: 网络连接问题")
            
            return False
    
    try:
        synthesis_ok = asyncio.run(test_synthesis())
    except Exception as e:
        print(f"❌ 测试语音合成异常: {e}")
        import traceback
        traceback.print_exc()
        synthesis_ok = False
    print()
    
    # 5. 总结
    print("[5/5] 诊断总结")
    print("-" * 80)
    
    if synthesis_ok:
        print("✅ Edge TTS 完全正常")
        print("   所有功能都可以使用")
        return True
    elif voices_ok:
        print("⚠️ Edge TTS 部分可用")
        print("   可以获取语音列表，但语音合成失败")
        print("   这通常是 Microsoft 服务端的问题")
        print()
        print("建议：")
        print("   1. 等待 10-30 分钟后重试")
        print("   2. 切换到其他 TTS 服务（如 Google TTS）")
        print("   3. 检查网络连接和防火墙设置")
        return False
    else:
        print("❌ Edge TTS 不可用")
        print("   无法连接到 Edge TTS 服务")
        print()
        print("建议：")
        print("   1. 检查网络连接")
        print("   2. 检查防火墙设置")
        print("   3. 尝试重新安装 edge-tts")
        print("   4. 切换到其他 TTS 服务")
        return False


if __name__ == "__main__":
    print()
    success = diagnose_edge_tts()
    print()
    print("=" * 80)
    print()
    
    sys.exit(0 if success else 1)
