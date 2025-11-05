#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断Edge TTS稳定性问题
分析为什么Edge TTS时好时坏
"""

import asyncio
import edge_tts
import aiohttp
import time
import os
from pathlib import Path
import tempfile

async def test_edge_tts_connection():
    """测试Edge TTS连接"""
    
    print("=" * 70)
    print("Edge TTS 稳定性诊断")
    print("=" * 70)
    
    # 1. 测试基本连接
    print("\n[测试1] 基本连接测试...")
    
    test_text = "Hello, this is a test."
    voice = "en-US-AriaNeural"
    
    try:
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
            temp_path = temp_file.name
        
        communicate = edge_tts.Communicate(
            text=test_text,
            voice=voice,
            rate="+0%",
            volume="+0%"
        )
        
        start_time = time.time()
        await communicate.save(temp_path)
        elapsed = time.time() - start_time
        
        if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
            file_size = os.path.getsize(temp_path)
            print(f"✅ 基本连接成功")
            print(f"   耗时: {elapsed:.2f}秒")
            print(f"   文件大小: {file_size} 字节")
            os.unlink(temp_path)
        else:
            print("❌ 基本连接失败：文件未生成")
            return False
            
    except Exception as e:
        print(f"❌ 基本连接失败: {e}")
        return False
    
    # 2. 测试连续请求（模拟实际使用）
    print("\n[测试2] 连续请求测试（10次）...")
    
    success_count = 0
    fail_count = 0
    response_times = []
    
    for i in range(10):
        try:
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                temp_path = temp_file.name
            
            communicate = edge_tts.Communicate(
                text=f"Test number {i+1}",
                voice=voice,
                rate="+0%",
                volume="+0%"
            )
            
            start_time = time.time()
            await communicate.save(temp_path)
            elapsed = time.time() - start_time
            
            if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
                success_count += 1
                response_times.append(elapsed)
                print(f"  {i+1}. ✅ 成功 ({elapsed:.2f}秒)")
                os.unlink(temp_path)
            else:
                fail_count += 1
                print(f"  {i+1}. ❌ 失败：文件未生成")
            
            # 短暂延迟，避免过快请求
            await asyncio.sleep(0.5)
            
        except Exception as e:
            fail_count += 1
            print(f"  {i+1}. ❌ 失败: {e}")
    
    print(f"\n连续请求结果:")
    print(f"  成功: {success_count}/10")
    print(f"  失败: {fail_count}/10")
    
    if response_times:
        avg_time = sum(response_times) / len(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        print(f"  平均响应时间: {avg_time:.2f}秒")
        print(f"  最快: {min_time:.2f}秒")
        print(f"  最慢: {max_time:.2f}秒")
    
    # 3. 测试不同端点
    print("\n[测试3] 测试不同WebSocket端点...")
    
    endpoints = [
        "wss://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1",
        "wss://speech.platform.bing.com/consumer/speech/synthesize/realtimestreaming/edge/v1",
    ]
    
    for endpoint in endpoints:
        try:
            print(f"\n测试端点: {endpoint}")
            # Edge TTS库内部使用固定端点，这里只是展示可能的端点
            print("  (注意: edge-tts库使用固定端点，此测试仅供参考)")
        except Exception as e:
            print(f"  ❌ 失败: {e}")
    
    # 4. 检查网络环境
    print("\n[测试4] 检查网络环境...")
    
    # 检查代理设置
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
    proxy_found = False
    
    for var in proxy_vars:
        value = os.environ.get(var)
        if value:
            print(f"  ⚠️  发现代理设置: {var}={value}")
            proxy_found = True
    
    if not proxy_found:
        print("  ✅ 未发现代理设置")
    
    # 5. 测试HTTP备用端点
    print("\n[测试5] 测试HTTP备用端点...")
    
    http_endpoints = [
        "https://speech.platform.bing.com/consumer/speech/synthesize/realtimestreaming/edge/v1",
        "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1",
    ]
    
    ssml = f"""
    <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
      <voice name="{voice}">
        <prosody rate="+0%" volume="+0%" pitch="+0%">Test HTTP endpoint</prosody>
      </voice>
    </speak>
    """.strip()
    
    headers = {
        "Content-Type": "application/ssml+xml",
        "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
        "Origin": "https://speech.microsoft.com",
        "Referer": "https://speech.microsoft.com/",
        "Accept": "*/*",
    }
    
    timeout = aiohttp.ClientTimeout(total=30, connect=10, sock_read=20)
    
    for endpoint in http_endpoints:
        try:
            print(f"\n测试: {endpoint}")
            async with aiohttp.ClientSession(timeout=timeout, trust_env=False) as session:
                start_time = time.time()
                async with session.post(endpoint, data=ssml.encode('utf-8'), headers=headers) as resp:
                    elapsed = time.time() - start_time
                    
                    if resp.status == 200:
                        data = await resp.read()
                        print(f"  ✅ 成功 (状态码: {resp.status}, 耗时: {elapsed:.2f}秒)")
                        print(f"     数据大小: {len(data)} 字节")
                    else:
                        text = await resp.text()
                        print(f"  ❌ 失败 (状态码: {resp.status})")
                        print(f"     响应: {text[:200]}")
        except Exception as e:
            print(f"  ❌ 失败: {e}")
    
    # 6. 分析结果
    print("\n" + "=" * 70)
    print("诊断结果分析")
    print("=" * 70)
    
    if success_count >= 8:
        print("\n✅ Edge TTS服务状态良好")
        print("   连接稳定，可以正常使用")
    elif success_count >= 5:
        print("\n⚠️  Edge TTS服务状态一般")
        print("   连接不太稳定，可能受到以下因素影响：")
        print("   1. 网络波动")
        print("   2. 微软服务器负载")
        print("   3. 地区限制")
    else:
        print("\n❌ Edge TTS服务状态较差")
        print("   连接不稳定，建议：")
        print("   1. 检查网络连接")
        print("   2. 尝试使用VPN")
        print("   3. 等待一段时间后重试")
        print("   4. 考虑使用其他TTS服务")
    
    # 7. 关于Edge TTS的说明
    print("\n" + "=" * 70)
    print("关于Edge TTS稳定性的说明")
    print("=" * 70)
    
    print("""
Edge TTS时好时坏的原因：

1. 【微软服务器状态】
   - Edge TTS是微软的免费服务
   - 微软可能随时调整服务策略
   - 服务器负载高时会限流或拒绝请求
   - 不同地区的服务器状态可能不同

2. 【限流机制】
   - 微软会对频繁请求进行限流
   - 短时间内大量请求会触发403/503错误
   - 限流时间通常为10-30分钟
   - 限流后需要等待一段时间才能恢复

3. 【网络因素】
   - 网络波动会影响WebSocket连接
   - 某些地区可能被限制访问
   - 代理设置可能导致连接失败
   - DNS解析问题也会影响连接

4. 【是否需要定期更新edge-tts库】
   ✅ 是的，建议定期更新！
   
   原因：
   - 微软可能更改API端点
   - 可能更改认证机制
   - 可能更改请求格式
   - edge-tts库会跟进这些变化
   
   更新方法：
   pip install --upgrade edge-tts
   
   建议更新频率：
   - 如果遇到频繁失败：立即更新
   - 正常使用：每1-2个月更新一次
   - 关注edge-tts的GitHub更新日志

5. 【为什么不能一直使用】
   - Edge TTS是免费服务，微软没有SLA保证
   - 微软可能随时调整或关闭服务
   - 商业使用可能违反服务条款
   - 建议准备备用TTS方案

6. 【改善稳定性的方法】
   ✅ 降低并发数（当前代码已实现）
   ✅ 添加重试机制（当前代码已实现）
   ✅ 添加HTTP备用端点（当前代码已实现）
   ✅ 清除代理设置（当前代码已实现）
   ✅ 添加请求间隔（当前代码已实现）
   
   额外建议：
   - 避免短时间内大量请求
   - 遇到限流时等待10-30分钟
   - 准备多个TTS服务作为备选
   - 考虑使用付费TTS服务（如Azure TTS）

7. 【当前代码的优化】
   当前实现已经包含了多项优化：
   - 智能重试机制
   - 降并发策略
   - HTTP备用端点
   - 代理清除
   - 错误检测和分类
   
   但仍然无法完全避免微软服务器端的问题。
""")
    
    return success_count >= 5

def main():
    """主函数"""
    try:
        result = asyncio.run(test_edge_tts_connection())
        
        print("\n" + "=" * 70)
        if result:
            print("✅ 诊断完成：Edge TTS当前可用")
        else:
            print("❌ 诊断完成：Edge TTS当前不稳定")
        print("=" * 70)
        
        return result
    except Exception as e:
        print(f"\n❌ 诊断过程出错: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
