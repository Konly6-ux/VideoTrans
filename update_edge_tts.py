#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 自动更新工具
用于开发环境中更新 edge-tts 到最新版本
"""

import subprocess
import sys
import os

def update_edge_tts():
    """更新 edge-tts 到最新版本"""
    print("=" * 60)
    print("   Edge TTS 自动更新工具")
    print("=" * 60)
    print()
    
    print("🔍 检查当前 edge-tts 版本...")
    try:
        import edge_tts
        current_version = getattr(edge_tts, '__version__', '未知')
        print(f"✅ 当前版本: {current_version}")
    except ImportError:
        print("❌ edge-tts 未安装")
        current_version = None
    
    print()
    print("📦 更新 edge-tts 到最新版本...")
    
    try:
        # 卸载旧版本
        if current_version:
            print("🗑️ 卸载旧版本...")
            subprocess.run(
                [sys.executable, "-m", "pip", "uninstall", "-y", "edge-tts"],
                check=True,
                capture_output=False
            )
            print("✅ 旧版本已卸载")
        
        # 安装最新版本
        print("📥 安装最新版本...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "edge-tts"],
            check=True,
            capture_output=False
        )
        print("✅ 安装完成")
        
        # 验证新版本
        print()
        print("🔍 验证新版本...")
        
        # 重新导入
        import importlib
        if 'edge_tts' in sys.modules:
            importlib.reload(sys.modules['edge_tts'])
        else:
            import edge_tts
        
        new_version = getattr(edge_tts, '__version__', '未知')
        print(f"✅ 新版本: {new_version}")
        
        # 测试功能
        print()
        print("🧪 测试 Edge TTS 功能...")
        
        import asyncio
        from pathlib import Path
        
        async def test_edge_tts():
            try:
                from edge_tts import Communicate
                
                # 创建临时目录
                temp_dir = Path("tmp") / "edge_tts_test"
                temp_dir.mkdir(parents=True, exist_ok=True)
                
                # 测试音频文件
                test_file = temp_dir / "test.mp3"
                
                # 生成测试音频
                communicate = Communicate(
                    "Hello, this is a test.",
                    voice="en-US-AriaNeural"
                )
                
                await communicate.save(str(test_file))
                
                # 检查文件
                if test_file.exists() and test_file.stat().st_size > 0:
                    print(f"✅ 测试成功: {test_file}")
                    print(f"📏 文件大小: {test_file.stat().st_size} bytes")
                    
                    # 清理测试文件
                    test_file.unlink()
                    return True
                else:
                    print(f"❌ 测试失败: 文件未生成")
                    return False
                    
            except Exception as e:
                print(f"❌ 测试失败: {e}")
                return False
        
        # 运行测试
        result = asyncio.run(test_edge_tts())
        
        print()
        print("=" * 60)
        if result:
            print("   ✅ Edge TTS 更新成功！")
        else:
            print("   ⚠️ Edge TTS 更新完成，但测试失败")
        print("=" * 60)
        
        return result
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 更新失败: {e}")
        print()
        print("💡 建议:")
        print("   1. 检查网络连接")
        print("   2. 尝试使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   3. 手动更新:")
        print("      pip install --upgrade edge-tts")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False

def main():
    """主函数"""
    success = update_edge_tts()
    
    print()
    input("按回车键退出...")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
