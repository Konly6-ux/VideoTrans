#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模拟打包环境测试
"""

import sys
import os

# 模拟打包环境
sys.frozen = True
sys._MEIPASS = os.path.dirname(os.path.abspath(__file__))

print("=" * 80)
print("模拟打包环境测试")
print("=" * 80)
print()

print(f"[ENV] sys.frozen = {getattr(sys, 'frozen', False)}")
print(f"[ENV] sys._MEIPASS = {getattr(sys, '_MEIPASS', 'N/A')}")
print(f"[ENV] sys.executable = {sys.executable}")
print()

# 测试安装
try:
    from videotrans.util.auto_dependency_updater import smart_updater
    
    print("[TEST] 测试安装 edge-tts...")
    print()
    
    # 安装旧版本
    print("[步骤 1] 安装旧版本 6.1.19...")
    success, msg = smart_updater.install_package("edge-tts", "6.1.19")
    print(f"结果: {success}, {msg}")
    print()
    
    # 验证旧版本
    print("[步骤 2] 验证旧版本...")
    try:
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        import edge_tts
        print(f"✅ 当前版本: {edge_tts.__version__}")
        print(f"✅ 模块路径: {edge_tts.__file__}")
    except Exception as e:
        print(f"❌ 导入失败: {e}")
    print()
    
    # 安装新版本
    print("[步骤 3] 安装新版本 7.2.7...")
    success, msg = smart_updater.install_package("edge-tts", "7.2.7")
    print(f"结果: {success}, {msg}")
    print()
    
    # 验证新版本
    print("[步骤 4] 验证新版本...")
    try:
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        import edge_tts
        print(f"✅ 当前版本: {edge_tts.__version__}")
        print(f"✅ 模块路径: {edge_tts.__file__}")
        
        if edge_tts.__version__ == "7.2.7":
            print(f"✅ 版本验证成功！")
        else:
            print(f"❌ 版本不匹配: 期望 7.2.7, 实际 {edge_tts.__version__}")
    except Exception as e:
        print(f"❌ 导入失败: {e}")
    print()
    
    # 检查 site-packages 目录
    print("[步骤 5] 检查 site-packages 目录...")
    exe_dir = os.path.dirname(sys.executable)
    site_packages = os.path.join(exe_dir, 'site-packages')
    
    if os.path.exists(site_packages):
        print(f"✅ site-packages 存在: {site_packages}")
        
        # 列出内容
        try:
            items = os.listdir(site_packages)
            print(f"   内容 ({len(items)} 项):")
            for item in items[:10]:  # 只显示前 10 项
                print(f"   - {item}")
            if len(items) > 10:
                print(f"   ... 还有 {len(items) - 10} 项")
        except Exception as e:
            print(f"   ❌ 无法列出内容: {e}")
    else:
        print(f"❌ site-packages 不存在: {site_packages}")
    print()
    
    print("=" * 80)
    print("测试完成")
    print("=" * 80)

except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
