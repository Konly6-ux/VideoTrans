#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试使用 pip show 动态获取 edge-tts 安装位置
"""

import sys
import os
import subprocess

def test_pip_show_location():
    """测试 pip show 获取位置"""
    print("=" * 60)
    print("pip show 动态获取位置测试")
    print("=" * 60)
    print()
    
    # 模拟打包环境
    print("📋 步骤 1: 模拟打包环境")
    print("-" * 60)
    sys.frozen = True
    print("✅ 已设置 sys.frozen = True")
    print()
    
    # 使用 pip show 查询
    print("📋 步骤 2: 使用 pip show 查询 edge-tts")
    print("-" * 60)
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", "edge-tts"],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        print(f"返回码: {result.returncode}")
        print()
        
        if result.returncode == 0:
            print("✅ pip show 成功")
            print()
            print("输出:")
            print(result.stdout)
            print()
            
            # 解析 Location
            print("📋 步骤 3: 解析 Location")
            print("-" * 60)
            
            site_packages_path = None
            for line in result.stdout.split('\n'):
                if line.startswith('Location:'):
                    site_packages_path = line.split(':', 1)[1].strip()
                    print(f"✅ 找到 Location: {site_packages_path}")
                    break
            
            if not site_packages_path:
                print("❌ 未找到 Location 行")
                return False
            
            print()
            
            # 验证路径
            print("📋 步骤 4: 验证路径")
            print("-" * 60)
            
            if os.path.exists(site_packages_path):
                print(f"✅ 路径存在: {site_packages_path}")
            else:
                print(f"❌ 路径不存在: {site_packages_path}")
                return False
            
            # 检查 edge_tts
            edge_path = os.path.join(site_packages_path, 'edge_tts')
            if os.path.exists(edge_path):
                print(f"✅ edge_tts 存在: {edge_path}")
                
                # 检查版本
                version_file = os.path.join(edge_path, '__version__.py')
                if os.path.exists(version_file):
                    with open(version_file, 'r', encoding='utf-8') as f:
                        for line in f:
                            if '__version__' in line:
                                version = line.split('=')[1].strip().strip('"\'')
                                print(f"📦 版本: {version}")
                                break
            else:
                print(f"❌ edge_tts 不存在: {edge_path}")
                return False
            
            print()
            
            # 测试导入
            print("📋 步骤 5: 测试导入")
            print("-" * 60)
            
            # 添加到 sys.path
            if site_packages_path not in sys.path:
                sys.path.insert(0, site_packages_path)
                print(f"✅ 已添加到 sys.path: {site_packages_path}")
            
            # 清除已导入的 edge_tts
            modules_to_remove = [key for key in sys.modules.keys() if 'edge_tts' in key]
            if modules_to_remove:
                print(f"🔄 清除 {len(modules_to_remove)} 个已导入的 edge_tts 模块")
                for module_name in modules_to_remove:
                    del sys.modules[module_name]
            
            try:
                import edge_tts
                print(f"✅ 导入成功")
                print(f"   📦 版本: {edge_tts.__version__}")
                print(f"   📁 路径: {edge_tts.__file__}")
                
                if '_MEI' in edge_tts.__file__:
                    print(f"   ⚠️ 从 _MEI 加载（不正确）")
                    result_success = False
                else:
                    print(f"   ✅ 从真实 site-packages 加载（正确）")
                    result_success = True
                
            except Exception as e:
                print(f"❌ 导入失败: {e}")
                import traceback
                traceback.print_exc()
                result_success = False
            
            print()
            
            # 恢复环境
            delattr(sys, 'frozen')
            
            if result_success:
                print("=" * 60)
                print("✅ 测试通过！pip show 方法可行")
                print("=" * 60)
            else:
                print("=" * 60)
                print("❌ 测试失败！")
                print("=" * 60)
            
            return result_success
        
        else:
            print(f"❌ pip show 失败")
            print(f"stderr: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_pip_show_location()
    sys.exit(0 if success else 1)
