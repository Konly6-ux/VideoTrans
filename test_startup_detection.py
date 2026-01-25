#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试启动时的 Edge TTS 检测逻辑
模拟用户点击"开始处理"按钮的场景
"""

import sys
import subprocess
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def step1_rollback():
    """步骤1：回退到失效版本"""
    print("=" * 60)
    print("步骤 1：回退到失效版本（6.1.19）")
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
            return True
        else:
            print(f"❌ 回退失败: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"❌ 回退异常: {e}")
        return False


def step2_test_detection():
    """步骤2：测试启动检测逻辑"""
    print()
    print("=" * 60)
    print("步骤 2：测试启动检测逻辑")
    print("=" * 60)
    print()
    
    try:
        print("[模拟] 用户点击'开始处理'按钮...")
        print()
        
        # 模拟 sp.py 中的检测逻辑
        import asyncio
        import edge_tts
        import tempfile
        import os
        
        async def quick_test():
            try:
                print("[测试] 快速测试 Edge TTS...")
                communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                    temp_file = f.name
                try:
                    await asyncio.wait_for(communicate.save(temp_file), timeout=10)
                    if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                        return True
                finally:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
            except Exception as e:
                error_msg = str(e).lower()
                print(f"[检测] 错误信息: {str(e)[:100]}...")
                # 检测 403 错误
                if "403" in error_msg:
                    print("[检测] 发现 403 错误")
                    return False
            return False
        
        edge_ok = asyncio.run(quick_test())
        
        if edge_ok:
            print("✅ Edge TTS 当前版本可用")
            return True
        else:
            print("❌ Edge TTS 服务不可用")
            print()
            print("[触发] 启动自动修复...")
            
            # 测试自动修复
            try:
                from videotrans.util.update_progress_dialog import show_update_progress_dialog
                
                print("[GUI] 显示自动修复进度对话框...")
                print("      （将弹出图形界面，请等待...）")
                print()
                
                fix_success, fix_message = show_update_progress_dialog()
                
                print()
                if fix_success:
                    print(f"✅ 自动修复成功: {fix_message}")
                    print("⚠️  请重新启动程序以应用更新")
                    return True
                else:
                    print(f"❌ 自动修复失败: {fix_message}")
                    return False
            
            except ImportError as ie:
                print(f"⚠️  GUI 不可用: {ie}")
                print("[降级] 使用命令行模式...")
                
                try:
                    from videotrans.util.auto_dependency_updater import auto_fix_dependencies
                    fix_success, fix_message = auto_fix_dependencies()
                    
                    if fix_success:
                        print(f"✅ 自动修复成功: {fix_message}")
                        return True
                    else:
                        print(f"❌ 自动修复失败: {fix_message}")
                        return False
                except Exception as e:
                    print(f"❌ 命令行修复失败: {e}")
                    return False
    
    except Exception as e:
        print(f"❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def step3_verify():
    """步骤3：验证修复结果"""
    print()
    print("=" * 60)
    print("步骤 3：验证修复结果")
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
    print("🧪 启动检测逻辑测试")
    print("模拟用户点击'开始处理'按钮的场景")
    print("\n")
    
    results = {}
    
    # 步骤1：回退到旧版本
    results['rollback'] = step1_rollback()
    if not results['rollback']:
        print("\n❌ 回退失败，测试终止")
        return 1
    
    # 步骤2：测试检测逻辑
    results['detection'] = step2_test_detection()
    
    # 步骤3：验证修复结果
    if results['detection']:
        results['verify'] = step3_verify()
    else:
        results['verify'] = False
    
    # 总结
    print()
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"1. 回退到旧版本: {'✅ 成功' if results['rollback'] else '❌ 失败'}")
    print(f"2. 启动检测逻辑: {'✅ 成功' if results['detection'] else '❌ 失败'}")
    print(f"3. 验证修复结果: {'✅ 成功' if results['verify'] else '⚠️ 需重启'}")
    print("=" * 60)
    
    if all(results.values()):
        print("\n🎉 所有测试通过！")
        print()
        print("📝 新的启动检测逻辑工作正常：")
        print("   - 快速检测 Edge TTS 可用性")
        print("   - 自动弹出修复对话框")
        print("   - 成功更新到最新版本")
        print()
        print("下一步：")
        print("   1. 重新构建程序: python 完全自动构建脚本.py")
        print("   2. 测试打包后的 exe 文件")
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
