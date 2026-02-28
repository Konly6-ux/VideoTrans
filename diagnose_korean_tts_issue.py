#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断韩语TTS问题
检查SSL证书、edge_tts配置等
"""

import sys
import os
from pathlib import Path

def diagnose_environment():
    """诊断运行环境"""
    print("=" * 70)
    print("   环境诊断")
    print("=" * 70)
    print()
    
    # 检查是否在打包环境
    is_frozen = getattr(sys, 'frozen', False)
    print(f"打包环境: {'是' if is_frozen else '否'}")
    
    if is_frozen and hasattr(sys, '_MEIPASS'):
        print(f"_MEIPASS: {sys._MEIPASS}")
    
    print(f"Python版本: {sys.version}")
    print(f"工作目录: {os.getcwd()}")
    print()

def diagnose_certifi():
    """诊断certifi证书"""
    print("=" * 70)
    print("   certifi 证书诊断")
    print("=" * 70)
    print()
    
    try:
        import certifi
        cert_path = certifi.where()
        print(f"certifi.where(): {cert_path}")
        
        if os.path.exists(cert_path):
            print(f"✅ 证书文件存在")
            file_size = os.path.getsize(cert_path)
            print(f"   文件大小: {file_size:,} bytes")
            
            # 读取前几行
            try:
                with open(cert_path, 'r', encoding='utf-8') as f:
                    first_line = f.readline().strip()
                    print(f"   第一行: {first_line}")
            except Exception as e:
                print(f"   ⚠️ 无法读取文件: {e}")
        else:
            print(f"❌ 证书文件不存在")
            
            # 检查_MEIPASS
            if hasattr(sys, '_MEIPASS'):
                meipass_cert = Path(sys._MEIPASS) / 'certifi' / 'cacert.pem'
                print(f"\n检查 _MEIPASS 中的证书:")
                print(f"   路径: {meipass_cert}")
                
                if meipass_cert.exists():
                    print(f"   ✅ 存在")
                    print(f"   大小: {meipass_cert.stat().st_size:,} bytes")
                else:
                    print(f"   ❌ 不存在")
                    
                    # 列出certifi目录
                    certifi_dir = Path(sys._MEIPASS) / 'certifi'
                    if certifi_dir.exists():
                        print(f"\n   certifi 目录内容:")
                        for item in certifi_dir.iterdir():
                            if item.is_file():
                                print(f"     📄 {item.name} ({item.stat().st_size:,} bytes)")
                            else:
                                print(f"     📁 {item.name}/")
                    else:
                        print(f"\n   ❌ certifi 目录不存在")
                        
                        # 列出_MEIPASS根目录
                        print(f"\n   _MEIPASS 根目录内容:")
                        for item in Path(sys._MEIPASS).iterdir():
                            if item.is_dir():
                                print(f"     📁 {item.name}/")
                            else:
                                print(f"     📄 {item.name}")
    except Exception as e:
        print(f"❌ certifi 诊断失败: {e}")
        import traceback
        traceback.print_exc()
    
    print()

def diagnose_ssl():
    """诊断SSL配置"""
    print("=" * 70)
    print("   SSL 配置诊断")
    print("=" * 70)
    print()
    
    try:
        import ssl
        import certifi
        
        # 创建SSL上下文
        try:
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            print(f"✅ SSL上下文创建成功")
            print(f"   使用证书: {certifi.where()}")
            print(f"   check_hostname: {ssl_context.check_hostname}")
            print(f"   verify_mode: {ssl_context.verify_mode}")
        except Exception as e:
            print(f"❌ SSL上下文创建失败: {e}")
            import traceback
            traceback.print_exc()
    except Exception as e:
        print(f"❌ SSL 诊断失败: {e}")
    
    print()

def diagnose_edge_tts():
    """诊断edge_tts"""
    print("=" * 70)
    print("   edge_tts 诊断")
    print("=" * 70)
    print()
    
    try:
        import edge_tts
        print(f"✅ edge_tts 已安装")
        print(f"   版本: {getattr(edge_tts, '__version__', '未知')}")
        
        # 检查Communicate类
        from edge_tts import Communicate
        print(f"✅ Communicate 类可用")
        
        # 测试创建Communicate对象
        try:
            comm = Communicate("测试", voice="ko-KR-SunHiNeural")
            print(f"✅ Communicate 对象创建成功")
        except Exception as e:
            print(f"❌ Communicate 对象创建失败: {e}")
    except Exception as e:
        print(f"❌ edge_tts 诊断失败: {e}")
        import traceback
        traceback.print_exc()
    
    print()

def test_korean_tts_simple():
    """简单测试韩语TTS"""
    print("=" * 70)
    print("   韩语 TTS 简单测试")
    print("=" * 70)
    print()
    
    try:
        import asyncio
        from edge_tts import Communicate
        from pathlib import Path
        
        async def test():
            try:
                # 创建临时目录
                temp_dir = Path("tmp") / "korean_test"
                temp_dir.mkdir(parents=True, exist_ok=True)
                
                # 测试文件
                test_file = temp_dir / "test.mp3"
                
                print(f"🎙️ 测试韩语TTS...")
                print(f"   语音: ko-KR-SunHiNeural")
                print(f"   文本: 안녕하세요")
                print(f"   输出: {test_file}")
                print()
                
                # 创建Communicate对象
                communicate = Communicate(
                    "안녕하세요",
                    voice="ko-KR-SunHiNeural"
                )
                
                print(f"📝 开始生成音频...")
                
                # 保存音频
                await communicate.save(str(test_file))
                
                print(f"✅ 音频生成完成")
                
                # 检查文件
                if test_file.exists():
                    file_size = test_file.stat().st_size
                    print(f"✅ 文件存在")
                    print(f"   大小: {file_size:,} bytes")
                    
                    if file_size > 100:
                        print(f"✅ 文件大小正常")
                        return True
                    else:
                        print(f"❌ 文件太小，可能是空文件")
                        return False
                else:
                    print(f"❌ 文件不存在")
                    return False
                    
            except Exception as e:
                print(f"❌ 测试失败: {e}")
                import traceback
                traceback.print_exc()
                return False
        
        # 运行测试
        result = asyncio.run(test())
        
        print()
        print("=" * 70)
        if result:
            print("   ✅ 韩语TTS测试成功")
        else:
            print("   ❌ 韩语TTS测试失败")
        print("=" * 70)
        
        return result
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print()
    print("🔍 韩语TTS问题诊断工具")
    print()
    
    # 1. 环境诊断
    diagnose_environment()
    
    # 2. certifi诊断
    diagnose_certifi()
    
    # 3. SSL诊断
    diagnose_ssl()
    
    # 4. edge_tts诊断
    diagnose_edge_tts()
    
    # 5. 简单测试
    test_korean_tts_simple()
    
    print()
    input("按回车键退出...")

if __name__ == "__main__":
    main()
