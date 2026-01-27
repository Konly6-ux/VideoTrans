#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试 Edge TTS 自动更新流程
模拟打包环境中的完整更新过程
"""

import sys
import os
import asyncio
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_complete_update_flow():
    """测试完整的更新流程"""
    print("=" * 80)
    print("完整测试 Edge TTS 自动更新流程")
    print("=" * 80)
    print()
    
    # 导入自动更新器
    from videotrans.util.auto_dependency_updater import smart_updater
    
    # 步骤 1: 获取当前版本
    print("[1/6] 获取当前版本...")
    current_version = smart_updater.get_current_version("edge-tts")
    print(f"  当前版本: {current_version}")
    print()
    
    # 步骤 2: 获取最新版本
    print("[2/6] 获取最新版本...")
    latest_version = smart_updater.get_latest_version_from_pypi("edge-tts")
    print(f"  最新版本: {latest_version}")
    print()
    
    # 步骤 3: 测试当前版本
    print("[3/6] 测试当前版本...")
    is_working, test_msg = smart_updater.test_edge_tts(timeout=10)
    print(f"  测试结果: {test_msg}")
    print(f"  是否可用: {is_working}")
    print()
    
    if is_working:
        print("✅ 当前版本可用，无需更新")
        return True
    
    # 步骤 4: 安装最新版本
    print("[4/6] 安装最新版本...")
    success, install_msg = smart_updater.install_package("edge-tts", latest_version)
    print(f"  安装结果: {install_msg}")
    print(f"  是否成功: {success}")
    print()
    
    if not success:
        print("❌ 安装失败")
        return False
    
    # 步骤 5: 重载模块
    print("[5/6] 重载模块...")
    
    # 模拟打包环境
    original_frozen = getattr(sys, 'frozen', False)
    sys.frozen = True
    
    try:
        # 删除所有 edge_tts 相关模块
        modules_to_remove = [key for key in list(sys.modules.keys()) if key.startswith('edge_tts')]
        print(f"  删除 {len(modules_to_remove)} 个模块")
        for module_name in modules_to_remove:
            del sys.modules[module_name]
        
        # 调整 sys.path 优先级
        import subprocess
        try:
            import shutil
            python_exe = shutil.which("python") or sys.executable
            result = subprocess.run(
                [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
                capture_output=True, text=True, timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            if result.returncode == 0:
                site_packages = result.stdout.strip()
                print(f"  系统 site-packages: {site_packages}")
                
                # 确保在 sys.path 最前面
                if site_packages in sys.path:
                    sys.path.remove(site_packages)
                sys.path.insert(0, site_packages)
                print(f"  已调整 sys.path 优先级")
        except Exception as e:
            print(f"  ⚠️ 调整 sys.path 失败: {e}")
        
        # 重新导入
        import edge_tts
        
        # 验证版本
        actual_version = edge_tts.__version__
        module_file = getattr(edge_tts, '__file__', 'Unknown')
        print(f"  实际加载的版本: {actual_version}")
        print(f"  模块路径: {module_file[:80]}...")
        
        if actual_version != latest_version:
            print(f"  ⚠️ 版本不匹配: 期望 {latest_version}，实际 {actual_version}")
        else:
            print(f"  ✅ 版本匹配")
        
    finally:
        sys.frozen = original_frozen
    
    print()
    
    # 步骤 6: 测试新版本
    print("[6/6] 测试新版本...")
    is_working, test_msg = smart_updater.test_edge_tts(timeout=10)
    print(f"  测试结果: {test_msg}")
    print(f"  是否可用: {is_working}")
    print()
    
    # 总结
    print("=" * 80)
    print("测试完成")
    print("=" * 80)
    print()
    
    if is_working:
        print(f"✅ 更新成功！当前版本: {latest_version}")
        return True
    else:
        print(f"❌ 更新后测试失败: {test_msg}")
        print()
        print("可能的原因：")
        print("1. Edge TTS 服务本身不可用（需要等待）")
        print("2. 网络问题（检查网络连接）")
        print("3. 版本不匹配（检查实际加载的版本）")
        return False

async def test_edge_tts_directly():
    """直接测试 Edge TTS"""
    print("\n" + "=" * 80)
    print("直接测试 Edge TTS")
    print("=" * 80)
    print()
    
    try:
        # 清除代理
        for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        # 导入 edge_tts
        import edge_tts
        
        print(f"Edge TTS 版本: {edge_tts.__version__}")
        print(f"模块路径: {edge_tts.__file__}")
        print()
        
        # 测试语音合成
        print("测试语音合成...")
        communicate = edge_tts.Communicate("Hello, this is a test.", voice="en-US-AriaNeural")
        
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
            temp_file = f.name
        
        try:
            await asyncio.wait_for(communicate.save(temp_file), timeout=10)
            
            if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                file_size = os.path.getsize(temp_file)
                print(f"✅ 测试成功！生成文件大小: {file_size} bytes")
                return True
            else:
                print(f"❌ 测试失败：生成的文件无效")
                return False
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    try:
        # 测试完整更新流程
        success = test_complete_update_flow()
        
        # 直接测试 Edge TTS
        direct_success = asyncio.run(test_edge_tts_directly())
        
        # 最终结果
        print("\n" + "=" * 80)
        print("最终结果")
        print("=" * 80)
        print()
        print(f"更新流程: {'✅ 成功' if success else '❌ 失败'}")
        print(f"直接测试: {'✅ 成功' if direct_success else '❌ 失败'}")
        print()
        
        sys.exit(0 if (success and direct_success) else 1)
        
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
