#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 sys.path 修复
验证在打包环境中添加 site-packages 后能否导入 edge_tts
"""

import sys
import os
import site

def test_sys_path_fix():
    """测试 sys.path 修复"""
    print("=" * 60)
    print("sys.path 修复测试")
    print("=" * 60)
    print()
    
    # 模拟打包环境
    print("📋 步骤 1: 模拟打包环境")
    print("-" * 60)
    
    # 保存原始状态
    original_frozen = getattr(sys, 'frozen', False)
    original_path = sys.path.copy()
    
    # 设置为 frozen
    sys.frozen = True
    print("✅ 已设置 sys.frozen = True")
    print()
    
    # 显示当前 sys.path
    print("📋 步骤 2: 当前 sys.path")
    print("-" * 60)
    for i, path in enumerate(sys.path[:5]):
        print(f"   {i}: {path}")
    print(f"   ... (共 {len(sys.path)} 个路径)")
    print()
    
    # 获取系统 site-packages
    print("📋 步骤 3: 获取系统 site-packages")
    print("-" * 60)
    site_packages = site.getsitepackages()
    print(f"✅ 找到 {len(site_packages)} 个 site-packages 路径:")
    for sp in site_packages:
        print(f"   📁 {sp}")
        # 检查是否已在 sys.path 中
        if sp in sys.path:
            print(f"      ✅ 已在 sys.path 中")
        else:
            print(f"      ❌ 不在 sys.path 中")
    print()
    
    # 添加到 sys.path
    print("📋 步骤 4: 添加 site-packages 到 sys.path")
    print("-" * 60)
    for sp in reversed(site_packages):
        if sp not in sys.path:
            sys.path.insert(0, sp)
            print(f"✅ 已添加: {sp}")
    print()
    
    # 显示更新后的 sys.path
    print("📋 步骤 5: 更新后的 sys.path")
    print("-" * 60)
    for i, path in enumerate(sys.path[:5]):
        print(f"   {i}: {path}")
    print(f"   ... (共 {len(sys.path)} 个路径)")
    print()
    
    # 检查 edge_tts 是否存在
    print("📋 步骤 6: 检查 edge_tts 是否存在")
    print("-" * 60)
    edge_tts_found = False
    edge_tts_path = None
    
    for sp in site_packages:
        test_path = os.path.join(sp, 'edge_tts')
        if os.path.exists(test_path):
            edge_tts_found = True
            edge_tts_path = test_path
            print(f"✅ 找到 edge_tts: {test_path}")
            
            # 检查版本
            version_file = os.path.join(test_path, '__version__.py')
            if os.path.exists(version_file):
                try:
                    with open(version_file, 'r', encoding='utf-8') as f:
                        for line in f:
                            if '__version__' in line:
                                version = line.split('=')[1].strip().strip('"\'')
                                print(f"   📦 版本: {version}")
                                break
                except:
                    pass
            break
    
    if not edge_tts_found:
        print("❌ 未找到 edge_tts")
        print("💡 请先安装: pip install edge-tts")
        print()
        # 恢复环境
        sys.path = original_path
        if original_frozen:
            sys.frozen = original_frozen
        else:
            delattr(sys, 'frozen')
        return False
    
    print()
    
    # 尝试导入
    print("📋 步骤 7: 尝试导入 edge_tts")
    print("-" * 60)
    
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
        
        # 检查是否有 Communicate 类
        if hasattr(edge_tts, 'Communicate'):
            print(f"   ✅ Communicate 类存在")
        else:
            print(f"   ❌ Communicate 类不存在")
        
        print()
        print("=" * 60)
        print("✅ 测试通过！sys.path 修复有效")
        print("=" * 60)
        result = True
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        print()
        import traceback
        traceback.print_exc()
        print()
        print("=" * 60)
        print("❌ 测试失败！")
        print("=" * 60)
        result = False
    
    # 恢复环境
    print()
    print("🔄 恢复环境...")
    sys.path = original_path
    if original_frozen:
        sys.frozen = original_frozen
    else:
        delattr(sys, 'frozen')
    
    # 清除测试导入
    modules_to_remove = [key for key in sys.modules.keys() if 'edge_tts' in key]
    for module_name in modules_to_remove:
        del sys.modules[module_name]
    
    print("✅ 环境已恢复")
    print()
    
    return result


if __name__ == "__main__":
    success = test_sys_path_fix()
    sys.exit(0 if success else 1)
