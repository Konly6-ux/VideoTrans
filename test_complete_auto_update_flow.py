#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试自动更新流程
模拟真实场景：回退版本 -> 触发错误 -> 自动修复
"""

import sys
import subprocess
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def step1_rollback_to_old_version():
    """步骤1：回退到旧版本"""
    print("=" * 60)
    print("步骤 1：回退到旧版本（6.1.19）")
    print("=" * 60)
    print()
    
    try:
        print("[执行] pip install edge-tts==6.1.19...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "edge-tts==6.1.19",
             "-i", "https://pypi.tuna.tsinghua.edu.cn/simple", "--quiet"],
            capture_output=True, text=True, timeout=60
        )
        
        if result.returncode == 0:
            print("✅ 成功回退到 edge-tts 6.1.19")
            
            # 验证版本
            import edge_tts
            print(f"   当前版本: {edge_tts.__version__}")
            return True
        else:
            print(f"❌ 回退失败: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"❌ 回退异常: {e}")
        return False


def step2_test_edge_tts_failure():
    """步骤2：测试 Edge TTS 是否失效"""
    print()
    print("=" * 60)
    print("步骤 2：测试 Edge TTS 是否失效")
    print("=" * 60)
    print()
    
    try:
        import asyncio
        import edge_tts
        import tempfile
        import os
        
        async def test_tts():
            try:
                communicate = edge_tts.Communicate(
                    "Test",
                    voice="en-US-AriaNeural"
                )
                
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.close()
                
                await communicate.save(temp_file.name)
                
                if os.path.exists(temp_file.name):
                    os.unlink(temp_file.name)
                    return True
                return False
            
            except Exception as e:
                error_msg = str(e)
                if "403" in error_msg:
                    print(f"✅ 检测到 403 错误（预期的失效状态）")
                    print(f"   错误信息: {error_msg[:100]}...")
                    return False
                else:
                    print(f"⚠️ 其他错误: {error_msg[:100]}...")
                    return False
        
        result = asyncio.run(test_tts())
        
        if result:
            print("⚠️ Edge TTS 仍然可用（未失效）")
            print("   可能需要等待一段时间才会失效")
            return False
        else:
            print("✅ Edge TTS 已失效（符合预期）")
            return True
    
    except Exception as e:
        print(f"❌ 测试异常: {e}")
        return False


def step3_test_auto_fix():
    """步骤3：测试自动修复"""
    print()
    print("=" * 60)
    print("步骤 3：测试自动修复功能")
    print("=" * 60)
    print()
    
    try:
        from videotrans.util.update_progress_dialog import show_update_progress_dialog
        
        print("[执行] 启动自动修复对话框...")
        print("   （将显示图形界面，请等待...）")
        print()
        
        success, message = show_update_progress_dialog()
        
        print()
        if success:
            print(f"✅ 自动修复成功: {message}")
            return True
        else:
            print(f"❌ 自动修复失败: {message}")
            return False
    
    except Exception as e:
        print(f"❌ 自动修复异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def step4_verify_fix():
    """步骤4：验证修复结果"""
    print()
    print("=" * 60)
    print("步骤 4：验证修复结果")
    print("=" * 60)
    print()
    
    try:
        # 重新导入以获取新版本
        import importlib
        if 'edge_tts' in sys.modules:
            importlib.reload(sys.modules['edge_tts'])
        
        import edge_tts
        print(f"[检查] 当前版本: {edge_tts.__version__}")
        
        # 测试是否可用
        import asyncio
        import tempfile
        import os
        
        async def test_tts():
            try:
                communicate = edge_tts.Communicate(
                    "Test after fix",
                    voice="en-US-AriaNeural"
                )
                
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.close()
                
                await communicate.save(temp_file.name)
                
                if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                    os.unlink(temp_file.name)
                    return True
                return False
            
            except Exception as e:
                print(f"   错误: {str(e)[:100]}...")
                return False
        
        result = asyncio.run(test_tts())
        
        if result:
            print("✅ Edge TTS 修复成功，功能正常")
            return True
        else:
            print("❌ Edge TTS 仍然不可用")
            print("⚠️  可能需要重启程序才能生效")
            return False
    
    except Exception as e:
        print(f"❌ 验证异常: {e}")
        return False


def main():
    """主函数"""
    print("\n")
    print("🧪 完整自动更新流程测试")
    print("\n")
    
    results = {}
    
    # 步骤1：回退到旧版本
    results['rollback'] = step1_rollback_to_old_version()
    if not results['rollback']:
        print("\n❌ 回退失败，测试终止")
        return 1
    
    # 步骤2：测试是否失效
    results['failure'] = step2_test_edge_tts_failure()
    
    # 步骤3：测试自动修复
    results['auto_fix'] = step3_test_auto_fix()
    if not results['auto_fix']:
        print("\n❌ 自动修复失败，测试终止")
        return 1
    
    # 步骤4：验证修复结果
    results['verify'] = step4_verify_fix()
    
    # 总结
    print()
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"1. 回退到旧版本: {'✅ 成功' if results['rollback'] else '❌ 失败'}")
    print(f"2. 检测失效状态: {'✅ 已失效' if results['failure'] else '⚠️ 未失效'}")
    print(f"3. 自动修复功能: {'✅ 成功' if results['auto_fix'] else '❌ 失败'}")
    print(f"4. 验证修复结果: {'✅ 成功' if results['verify'] else '⚠️ 需重启'}")
    print("=" * 60)
    
    if all(results.values()):
        print("\n🎉 所有测试通过！")
        print()
        print("📝 注意事项：")
        print("   - 如果步骤4显示需要重启，请重启程序后再次测试")
        print("   - 自动修复功能已集成到主程序中")
        print("   - 用户使用时会自动触发修复流程")
        return 0
    else:
        print("\n⚠️ 部分测试未通过")
        if not results['verify']:
            print()
            print("💡 建议：")
            print("   请重启 Python 进程或重新运行测试")
        return 1


if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
