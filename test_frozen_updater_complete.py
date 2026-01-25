#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试打包环境更新器
"""

import sys
import os

# 模拟打包环境
print("=" * 80)
print("模拟打包环境 - 完整测试")
print("=" * 80)
print()

# 设置 frozen 标志
sys.frozen = True
sys._MEIPASS = os.path.dirname(os.path.abspath(__file__))

print(f"[ENV] sys.frozen = {sys.frozen}")
print(f"[ENV] sys._MEIPASS = {sys._MEIPASS}")
print(f"[ENV] sys.executable = {sys.executable}")
print()

# 测试打包环境更新器
try:
    from videotrans.util.edge_tts_updater_frozen import frozen_updater
    
    print("[TEST 1] 测试获取最新版本")
    print("-" * 80)
    version = frozen_updater.get_latest_version_from_pypi()
    if version:
        print(f"✅ 最新版本: {version}")
    else:
        print(f"❌ 获取失败")
    print()
    
    print("[TEST 2] 测试下载包")
    print("-" * 80)
    success, result = frozen_updater.download_package("7.2.7")
    if success:
        print(f"✅ 下载成功: {result}")
        whl_path = result
        
        # 检查文件
        if os.path.exists(whl_path):
            file_size = os.path.getsize(whl_path)
            print(f"✅ 文件大小: {file_size} 字节")
        
        # 清理
        try:
            os.remove(whl_path)
            print(f"✅ 已清理临时文件")
        except:
            pass
    else:
        print(f"❌ 下载失败: {result}")
    print()
    
    print("[TEST 3] 测试完整更新流程")
    print("-" * 80)
    print("⚠️ 这将实际安装 edge-tts 7.2.7")
    print("是否继续？(y/n): ", end="")
    
    try:
        response = input().strip().lower()
        if response != 'y':
            print("⏭️ 跳过完整更新测试")
        else:
            print()
            success, message = frozen_updater.update_edge_tts("7.2.7")
            print()
            print("-" * 80)
            if success:
                print(f"✅ 更新成功: {message}")
                
                # 验证
                print()
                print("[VERIFY] 验证安装")
                print("-" * 80)
                try:
                    if 'edge_tts' in sys.modules:
                        del sys.modules['edge_tts']
                    
                    import edge_tts
                    print(f"✅ 版本: {edge_tts.__version__}")
                    print(f"✅ 路径: {edge_tts.__file__}")
                    
                    if edge_tts.__version__ == "7.2.7":
                        print(f"✅ 版本验证成功！")
                    else:
                        print(f"⚠️ 版本不匹配: {edge_tts.__version__}")
                except Exception as e:
                    print(f"❌ 验证失败: {e}")
            else:
                print(f"❌ 更新失败: {message}")
    except:
        print("⏭️ 跳过完整更新测试")
    
    print()
    print("=" * 80)
    print("测试完成")
    print("=" * 80)

except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
