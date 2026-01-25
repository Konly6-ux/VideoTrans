#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安装一个已知不可用的 Edge TTS 版本
用于测试自动修复功能
"""

import sys
import subprocess
import asyncio
import tempfile
import os

def install_version(version: str) -> bool:
    """安装指定版本"""
    try:
        print(f"正在安装 edge-tts=={version}...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", f"edge-tts=={version}",
             "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
             "--quiet", "--disable-pip-version-check"],
            capture_output=True, text=True, timeout=120
        )
        
        if result.returncode == 0:
            print(f"✅ 安装成功: edge-tts=={version}")
            return True
        else:
            print(f"❌ 安装失败: {result.stderr[:100]}")
            return False
    except Exception as e:
        print(f"❌ 安装异常: {e}")
        return False


async def test_edge_tts():
    """测试 Edge TTS 是否可用"""
    try:
        # 清除代理
        for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        # 重新导入
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        
        import edge_tts
        
        print(f"测试 edge-tts {edge_tts.__version__}...")
        
        communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
        
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
            temp_file = f.name
        
        try:
            await asyncio.wait_for(communicate.save(temp_file), timeout=10)
            
            if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                print("✅ Edge TTS 可用")
                return True
            else:
                print("❌ Edge TTS 不可用（文件无效）")
                return False
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
    
    except Exception as e:
        error_msg = str(e)
        if "403" in error_msg:
            print("❌ Edge TTS 不可用（403 错误）")
        else:
            print(f"❌ Edge TTS 不可用: {error_msg[:50]}")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("安装不可用的 Edge TTS 版本（用于测试）")
    print("=" * 60)
    print()
    
    # 已知不可用的版本
    broken_versions = [
        "6.1.19",  # 2026-01-21 开始失效
        "7.2.3",   # 使用新端点但不稳定
        "7.2.2",
    ]
    
    print("选择要安装的版本：")
    for i, version in enumerate(broken_versions, 1):
        print(f"  {i}. edge-tts {version}")
    print()
    
    choice = input("请输入选项（1-3，默认 1）: ").strip()
    
    if not choice:
        choice = "1"
    
    try:
        index = int(choice) - 1
        if 0 <= index < len(broken_versions):
            version = broken_versions[index]
        else:
            print("无效选项，使用默认版本 6.1.19")
            version = "6.1.19"
    except ValueError:
        print("无效输入，使用默认版本 6.1.19")
        version = "6.1.19"
    
    print()
    print(f"将安装 edge-tts {version}")
    print()
    
    # 安装
    if install_version(version):
        print()
        print("测试安装的版本...")
        is_working = asyncio.run(test_edge_tts())
        
        print()
        print("=" * 60)
        if is_working:
            print("⚠️ 警告：这个版本实际上是可用的")
            print("   可能 Edge TTS 服务已经恢复")
            print("   建议尝试其他版本")
        else:
            print("✅ 成功安装不可用的版本")
            print()
            print("现在可以测试自动修复功能：")
            print("1. 启动主程序: python sp.py")
            print("2. 点击'开始处理'按钮")
            print("3. 观察是否弹出自动修复对话框")
        print("=" * 60)
    else:
        print()
        print("❌ 安装失败")
    
    print()
    input("按任意键退出...")


if __name__ == "__main__":
    main()
