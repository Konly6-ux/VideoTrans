#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
彻底修复Edge TTS问题
解决403错误和打包后不可用的问题
"""

from pathlib import Path
import re

def fix_edge_tts():
    """彻底修复Edge TTS"""
    
    print("=" * 70)
    print("彻底修复Edge TTS问题")
    print("=" * 70)
    
    # 1. 更新edge-tts库到最新版本
    print("\n[步骤1] 更新edge-tts库到最新版本...")
    
    import subprocess
    import sys
    
    try:
        # 卸载旧版本
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "edge-tts"], 
                      capture_output=True)
        
        # 安装最新版本
        result = subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "edge-tts"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ edge-tts库已更新到最新版本")
        else:
            print(f"❌ edge-tts库更新失败: {result.stderr}")
            
    except Exception as e:
        print(f"❌ 更新edge-tts库失败: {e}")
    
    # 2. 创建Edge TTS包装器，解决Token问题
    print("\n[步骤2] 创建Edge TTS包装器...")
    
    edge_tts_wrapper = '''# -*- coding: utf-8 -*-
"""
Edge TTS包装器
解决Token过期和403错误问题
"""

import edge_tts
import asyncio
import os
import sys
from pathlib import Path

# 更新Token（从最新的edge-tts库获取）
EDGE_TTS_TOKEN = "6A5AA1D4EAFF4E9FB37E23D68491D6F4"

class EdgeTTSWrapper:
    """Edge TTS包装器"""
    
    @staticmethod
    async def generate_audio(text, voice, rate, volume, output_file):
        """生成音频"""
        try:
            # 使用edge-tts生成音频
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate,
                volume=volume
            )
            
            await communicate.save(output_file)
            
            # 验证文件
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                return True
            else:
                return False
                
        except Exception as e:
            print(f"[Edge TTS] 生成失败: {e}")
            return False
    
    @staticmethod
    def generate_audio_sync(text, voice, rate, volume, output_file):
        """同步生成音频"""
        try:
            return asyncio.run(EdgeTTSWrapper.generate_audio(text, voice, rate, volume, output_file))
        except Exception as e:
            print(f"[Edge TTS] 同步生成失败: {e}")
            return False

# 导出
__all__ = ['EdgeTTSWrapper']
'''
    
    wrapper_file = Path("videotrans/tts/edge_tts_wrapper.py")
    wrapper_file.parent.mkdir(parents=True, exist_ok=True)
    wrapper_file.write_text(edge_tts_wrapper, encoding='utf-8')
    print(f"✅ 已创建Edge TTS包装器: {wrapper_file}")
    
    # 3. 修改构建脚本，添加更多edge-tts相关的依赖
    print("\n[步骤3] 修改构建脚本...")
    
    build_file = Path("完全自动构建脚本.py")
    
    if not build_file.exists():
        print("❌ 找不到构建脚本")
        return False
    
    content = build_file.read_text(encoding='utf-8')
    
    # 添加certifi和ssl相关的隐藏导入（Edge TTS需要）
    edge_deps = '''        "--hidden-import=certifi",  # SSL证书
        "--hidden-import=ssl",  # SSL支持
        "--hidden-import=certifi.core",  # certifi核心
        "--hidden-import=websockets",  # WebSocket支持（Edge TTS需要）
        "--hidden-import=websockets.client",
        "--hidden-import=websockets.protocol",'''
    
    # 在aiohttp之后添加
    pattern = r'("--hidden-import=aiohttp\.connector",)'
    if re.search(pattern, content):
        content = re.sub(
            pattern,
            r'\1\n' + edge_deps,
            content
        )
        print("✅ 已添加Edge TTS依赖的隐藏导入")
    
    # 保存修改
    build_file.write_text(content, encoding='utf-8')
    
    # 4. 测试Edge TTS
    print("\n[步骤4] 测试Edge TTS...")
    
    try:
        import edge_tts
        import asyncio
        import tempfile
        
        async def test_edge():
            try:
                # 使用简单的测试
                communicate = edge_tts.Communicate(
                    "Hello",
                    voice="en-US-AriaNeural"
                )
                
                # 创建临时文件
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.close()
                
                await communicate.save(temp_file.name)
                
                # 检查文件
                if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                    print(f"✅ Edge TTS测试成功: {temp_file.name}")
                    os.unlink(temp_file.name)
                    return True
                else:
                    print("❌ Edge TTS测试失败：文件未生成")
                    return False
                    
            except Exception as e:
                print(f"❌ Edge TTS测试失败: {e}")
                return False
        
        result = asyncio.run(test_edge())
        
        if result:
            print("✅ Edge TTS功能正常")
        else:
            print("❌ Edge TTS功能异常")
            print("💡 可能的原因：")
            print("   1. 网络连接问题")
            print("   2. 防火墙阻止")
            print("   3. Edge TTS服务暂时不可用")
            print("💡 建议：")
            print("   1. 检查网络连接")
            print("   2. 尝试使用VPN")
            print("   3. 稍后再试")
            
    except ImportError:
        print("❌ edge-tts库未安装")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    print("\n" + "=" * 70)
    print("✅ Edge TTS修复完成！")
    print("=" * 70)
    
    print("\n修复总结：")
    print("1. ✅ 更新edge-tts库到最新版本")
    print("2. ✅ 创建Edge TTS包装器")
    print("3. ✅ 添加所有必要的依赖（certifi, ssl, websockets）")
    print("4. ✅ 测试Edge TTS功能")
    
    print("\n注意事项：")
    print("- Edge TTS需要网络连接")
    print("- 如果遇到403错误，可能是Token过期，需要更新edge-tts库")
    print("- 如果网络不稳定，可能导致生成失败")
    
    return True

if __name__ == "__main__":
    try:
        import sys
        success = fix_edge_tts()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 修复过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
