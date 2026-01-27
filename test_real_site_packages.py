#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试获取真实的 site-packages 路径
验证在打包环境中能否正确获取系统 site-packages
"""

import sys
import os

def test_real_site_packages():
    """测试获取真实的 site-packages"""
    print("=" * 60)
    print("真实 site-packages 路径测试")
    print("=" * 60)
    print()
    
    # 模拟打包环境
    print("📋 步骤 1: 模拟打包环境")
    print("-" * 60)
    sys.frozen = True
    print("✅ 已设置 sys.frozen = True")
    print()
    
    # 方法1：使用 site.getsitepackages()
    print("📋 步骤 2: 使用 site.getsitepackages()")
    print("-" * 60)
    import site
    site_packages_from_site = site.getsitepackages()
    print(f"找到 {len(site_packages_from_site)} 个路径:")
    for sp in site_packages_from_site:
        print(f"   📁 {sp}")
        if '_MEI' in sp:
            print(f"      ⚠️ 这是 _MEI 临时目录，不是真实的 site-packages")
    print()
    
    # 方法2：使用 sys.base_prefix
    print("📋 步骤 3: 使用 sys.base_prefix")
    print("-" * 60)
    base_prefix = getattr(sys, 'base_prefix', sys.prefix)
    print(f"base_prefix: {base_prefix}")
    
    possible_paths = [
        os.path.join(base_prefix, 'Lib', 'site-packages'),
        os.path.join(base_prefix, 'site-packages'),
    ]
    
    print(f"可能的路径:")
    for path in possible_paths:
        exists = os.path.exists(path)
        print(f"   {'✅' if exists else '❌'} {path}")
    print()
    
    # 方法3：从 sys.path 中查找
    print("📋 步骤 4: 从 sys.path 中查找")
    print("-" * 60)
    print(f"sys.path 中的 site-packages 路径:")
    for path in sys.path:
        if 'site-packages' in path:
            is_mei = '_MEI' in path
            print(f"   {'⚠️' if is_mei else '✅'} {path}")
            if is_mei:
                print(f"      (这是 _MEI 临时目录)")
    print()
    
    # 综合方法：获取真实的 site-packages
    print("📋 步骤 5: 综合方法获取真实 site-packages")
    print("-" * 60)
    
    real_site_packages = []
    
    # 从 base_prefix 构建
    for sp in possible_paths:
        if os.path.exists(sp):
            real_site_packages.append(sp)
    
    # 从 sys.path 中找（排除 _MEI）
    for path in sys.path:
        if 'site-packages' in path and '_MEI' not in path and path not in real_site_packages:
            if os.path.exists(path):
                real_site_packages.append(path)
    
    print(f"找到 {len(real_site_packages)} 个真实 site-packages 路径:")
    for sp in real_site_packages:
        print(f"   ✅ {sp}")
        
        # 检查是否有 edge_tts
        edge_path = os.path.join(sp, 'edge_tts')
        if os.path.exists(edge_path):
            print(f"      📦 包含 edge_tts")
            
            # 检查版本
            version_file = os.path.join(edge_path, '__version__.py')
            if os.path.exists(version_file):
                try:
                    with open(version_file, 'r', encoding='utf-8') as f:
                        for line in f:
                            if '__version__' in line:
                                version = line.split('=')[1].strip().strip('"\'')
                                print(f"      📦 版本: {version}")
                                break
                except:
                    pass
    print()
    
    # 测试导入
    print("📋 步骤 6: 测试导入")
    print("-" * 60)
    
    # 添加到 sys.path
    for sp in reversed(real_site_packages):
        if sp not in sys.path:
            sys.path.insert(0, sp)
            print(f"✅ 已添加到 sys.path: {sp}")
    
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
            result = False
        else:
            print(f"   ✅ 从真实 site-packages 加载（正确）")
            result = True
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        result = False
    
    print()
    
    # 恢复环境
    delattr(sys, 'frozen')
    
    if result:
        print("=" * 60)
        print("✅ 测试通过！可以正确获取真实 site-packages")
        print("=" * 60)
    else:
        print("=" * 60)
        print("❌ 测试失败！")
        print("=" * 60)
    
    return result


if __name__ == "__main__":
    success = test_real_site_packages()
    sys.exit(0 if success else 1)
