#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 Edge TTS 真实状态
检查是否真的所有版本都不可用
"""

import sys
import asyncio
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

async def test_edge_tts_with_version(version: str) -> bool:
    """测试指定版本的 Edge TTS"""
    try:
        # 清除代理
        import os
        for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        # 重新导入
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        
        import edge_tts
        import tempfile
        
        print(f"   测试版本 {version}...")
        
        # 测试多个语音
        voices = ["en-US-AriaNeural", "zh-CN-XiaoxiaoNeural", "ja-JP-NanamiNeural"]
        
        for voice in voices:
            try:
                communicate = edge_tts.Communicate("test", voice=voice)
                
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                    temp_file = f.name
                
                try:
                    await asyncio.wait_for(communicate.save(temp_file), timeout=15)
                    
                    if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                        print(f"   ✅ 版本 {version} 使用 {voice} 测试成功")
                        os.remove(temp_file)
                        return True
                finally:
                    if os.path.exists(temp_file):
                        try:
                            os.remove(temp_file)
                        except:
                            pass
            except Exception as e:
                error_msg = str(e)
                if "403" in error_msg:
                    print(f"   ❌ 版本 {version} 使用 {voice} 返回 403")
                else:
                    print(f"   ⚠️ 版本 {version} 使用 {voice} 错误: {error_msg[:50]}...")
        
        return False
        
    except Exception as e:
        print(f"   ❌ 版本 {version} 测试异常: {e}")
        return False


def get_latest_version_from_pypi() -> str:
    """从 PyPI 获取最新版本"""
    try:
        import requests
        response = requests.get('https://pypi.org/pypi/edge-tts/json', timeout=10)
        if response.status_code == 200:
            data = response.json()
            latest = data['info']['version']
            print(f"📦 PyPI 最新版本: {latest}")
            return latest
    except Exception as e:
        print(f"⚠️ 获取 PyPI 版本失败: {e}")
    return None


def install_version(version: str) -> bool:
    """安装指定版本"""
    try:
        print(f"   安装 edge-tts=={version}...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", f"edge-tts=={version}",
             "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
             "--quiet", "--disable-pip-version-check"],
            capture_output=True, text=True, timeout=120
        )
        
        if result.returncode == 0:
            print(f"   ✅ 安装成功")
            return True
        else:
            print(f"   ❌ 安装失败: {result.stderr[:100]}")
            return False
    except Exception as e:
        print(f"   ❌ 安装异常: {e}")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("Edge TTS 真实状态测试")
    print("=" * 60)
    print()
    
    # 1. 获取 PyPI 最新版本
    print("[1/3] 获取 PyPI 最新版本...")
    latest = get_latest_version_from_pypi()
    print()
    
    # 2. 测试当前版本
    print("[2/3] 测试当前安装的版本...")
    try:
        import edge_tts
        current = edge_tts.__version__
        print(f"   当前版本: {current}")
        
        current_ok = asyncio.run(test_edge_tts_with_version(current))
        print()
    except ImportError:
        print("   ⚠️ edge-tts 未安装")
        current_ok = False
        current = None
        print()
    
    # 3. 测试最新版本
    if latest and latest != current:
        print(f"[3/3] 测试最新版本 {latest}...")
        if install_version(latest):
            latest_ok = asyncio.run(test_edge_tts_with_version(latest))
        else:
            latest_ok = False
        print()
    else:
        latest_ok = current_ok
    
    # 总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    if current:
        print(f"当前版本 {current}: {'✅ 可用' if current_ok else '❌ 不可用'}")
    if latest:
        print(f"最新版本 {latest}: {'✅ 可用' if latest_ok else '❌ 不可用'}")
    print("=" * 60)
    print()
    
    if not current_ok and not latest_ok:
        print("⚠️ 所有版本都不可用")
        print()
        print("可能的原因：")
        print("1. Edge TTS 服务暂时不可用（微软服务器问题）")
        print("2. 网络连接问题")
        print("3. 防火墙或代理设置问题")
        print("4. 需要等待一段时间后重试")
        print()
        print("建议：")
        print("1. 等待 10-30 分钟后重试")
        print("2. 检查网络连接")
        print("3. 切换到其他 TTS 服务（如 Google TTS）")
    elif latest_ok:
        print(f"✅ 最新版本 {latest} 可用")
        print()
        print("建议：")
        print("1. 使用最新版本")
        print("2. 更新自动修复系统以使用最新版本")
    
    return 0 if (current_ok or latest_ok) else 1


if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
