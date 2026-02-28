#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试打包后的韩语TTS功能
用于验证SSL证书是否正确打包
"""

import sys
import os
from pathlib import Path

def test_certifi_path():
    """测试certifi证书路径"""
    print("=" * 60)
    print("   测试 certifi 证书路径")
    print("=" * 60)
    print()
    
    # 检查是否在打包环境
    if getattr(sys, 'frozen', False):
        print("✅ 运行在打包环境（EXE）")
        if hasattr(sys, '_MEIPASS'):
            print(f"📁 _MEIPASS 路径: {sys._MEIPASS}")
    else:
        print("⚠️ 运行在开发环境")
    
    print()
    
    # 测试certifi
    try:
        import certifi
        cert_path = certifi.where()
        print(f"📄 certifi.where() 返回: {cert_path}")
        
        if os.path.exists(cert_path):
            print(f"✅ 证书文件存在")
            file_size = os.path.getsize(cert_path)
            print(f"📏 文件大小: {file_size} bytes")
        else:
            print(f"❌ 证书文件不存在")
            
            # 检查_MEIPASS中的证书
            if hasattr(sys, '_MEIPASS'):
                meipass_cert = Path(sys._MEIPASS) / 'certifi' / 'cacert.pem'
                print(f"🔍 检查 _MEIPASS 中的证书: {meipass_cert}")
                
                if meipass_cert.exists():
                    print(f"✅ _MEIPASS 中的证书存在")
                    file_size = meipass_cert.stat().st_size
                    print(f"📏 文件大小: {file_size} bytes")
                else:
                    print(f"❌ _MEIPASS 中的证书也不存在")
                    
                    # 列出_MEIPASS中的内容
                    print(f"📁 _MEIPASS 目录内容:")
                    meipass_path = Path(sys._MEIPASS)
                    for item in meipass_path.iterdir():
                        if item.is_dir():
                            print(f"   📁 {item.name}/")
                        else:
                            print(f"   📄 {item.name}")
                    
                    # 检查certifi目录
                    certifi_dir = meipass_path / 'certifi'
                    if certifi_dir.exists():
                        print(f"📁 certifi 目录内容:")
                        for item in certifi_dir.iterdir():
                            if item.is_file():
                                print(f"   📄 {item.name} ({item.stat().st_size} bytes)")
                            else:
                                print(f"   📁 {item.name}/")
    except Exception as e:
        print(f"❌ certifi 测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_korean_tts():
    """测试韩语TTS"""
    print()
    print("=" * 60)
    print("   测试韩语 TTS")
    print("=" * 60)
    print()
    
    try:
        import asyncio
        from edge_tts import Communicate
        import ssl
        import certifi
        
        async def test_korean():
            try:
                # 创建SSL上下文
                ssl_context = ssl.create_default_context(cafile=certifi.where())
                ssl_context.check_hostname = True
                ssl_context.verify_mode = ssl.CERT_REQUIRED
                
                print(f"✅ SSL上下文创建成功")
                print(f"📄 使用证书: {certifi.where()}")
                
                # 创建临时目录
                temp_dir = Path("tmp") / "korean_tts_test"
                temp_dir.mkdir(parents=True, exist_ok=True)
                
                # 测试韩语TTS
                test_file = temp_dir / "korean_test.mp3"
                
                print(f"🎙️ 测试韩语TTS...")
                print(f"   语音: ko-KR-SunHiNeural")
                print(f"   文本: 안녕하세요")
                
                # 使用aiohttp连接器
                import aiohttp
                connector = aiohttp.TCPConnector(
                    ssl=ssl_context,
                    limit=10,
                    ttl_dns_cache=300
                )
                
                async with aiohttp.ClientSession(connector=connector) as session:
                    communicate = Communicate(
                        "안녕하세요",
                        voice="ko-KR-SunHiNeural",
                        rate="+0%",
                        volume="+0%"
                    )
                    
                    await communicate.save(str(test_file))
                
                # 检查文件
                if test_file.exists() and test_file.stat().st_size > 0:
                    print(f"✅ 韩语TTS测试成功")
                    print(f"📄 文件: {test_file}")
                    print(f"📏 大小: {test_file.stat().st_size} bytes")
                    return True
                else:
                    print(f"❌ 韩语TTS测试失败: 文件未生成或为空")
                    return False
                    
            except Exception as e:
                print(f"❌ 韩语TTS测试失败: {e}")
                import traceback
                traceback.print_exc()
                return False
        
        # 运行测试
        result = asyncio.run(test_korean())
        
        print()
        print("=" * 60)
        if result:
            print("   ✅ 韩语TTS功能正常")
        else:
            print("   ❌ 韩语TTS功能异常")
        print("=" * 60)
        
        return result
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print()
    print("🧪 测试打包后的韩语TTS功能")
    print()
    
    # 测试certifi路径
    test_certifi_path()
    
    # 测试韩语TTS
    test_korean_tts()
    
    print()
    input("按回车键退出...")

if __name__ == "__main__":
    main()
