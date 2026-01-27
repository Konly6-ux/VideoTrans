#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 Edge TTS 模块重载修复
验证在打包环境中能否正确加载新版本
"""

import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_module_reload():
    """测试模块重载"""
    print("=" * 80)
    print("测试 Edge TTS 模块重载修复")
    print("=" * 80)
    print()
    
    # 1. 模拟打包环境
    print("[1/5] 模拟打包环境...")
    original_frozen = getattr(sys, 'frozen', False)
    sys.frozen = True
    print(f"  sys.frozen = {sys.frozen}")
    print()
    
    # 2. 第一次导入（模拟旧版本）
    print("[2/5] 第一次导入 edge-tts...")
    try:
        import edge_tts
        version1 = edge_tts.__version__
        file1 = getattr(edge_tts, '__file__', 'Unknown')
        print(f"  版本: {version1}")
        print(f"  路径: {file1}")
    except ImportError as e:
        print(f"  ❌ 导入失败: {e}")
        return False
    print()
    
    # 3. 清除模块并调整 sys.path
    print("[3/5] 清除模块并调整 sys.path...")
    modules_to_remove = [key for key in list(sys.modules.keys()) if key.startswith('edge_tts')]
    print(f"  删除 {len(modules_to_remove)} 个模块")
    for module_name in modules_to_remove:
        del sys.modules[module_name]
    
    # 获取系统 site-packages 路径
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
        else:
            print(f"  ❌ 获取 site-packages 失败: {result.stderr}")
    except Exception as e:
        print(f"  ❌ 调整 sys.path 失败: {e}")
    print()
    
    # 4. 第二次导入（应该加载新版本）
    print("[4/5] 第二次导入 edge-tts...")
    try:
        import edge_tts
        version2 = edge_tts.__version__
        file2 = getattr(edge_tts, '__file__', 'Unknown')
        print(f"  版本: {version2}")
        print(f"  路径: {file2}")
        
        # 验证是否从系统 site-packages 加载
        if 'site-packages' in file2 and 'edge_tts_default' not in file2:
            print(f"  ✅ 成功从系统 site-packages 加载")
        else:
            print(f"  ⚠️ 未从系统 site-packages 加载")
    except ImportError as e:
        print(f"  ❌ 导入失败: {e}")
        return False
    print()
    
    # 5. 恢复环境
    print("[5/5] 恢复环境...")
    sys.frozen = original_frozen
    print(f"  sys.frozen = {sys.frozen}")
    print()
    
    # 总结
    print("=" * 80)
    print("测试完成")
    print("=" * 80)
    print()
    
    if version1 == version2:
        print(f"⚠️ 版本未变化: {version1} -> {version2}")
        print("💡 这可能是正常的（如果系统只安装了一个版本）")
    else:
        print(f"✅ 版本已更新: {version1} -> {version2}")
    
    if 'site-packages' in file2 and 'edge_tts_default' not in file2:
        print(f"✅ 模块从系统 site-packages 加载")
        return True
    else:
        print(f"❌ 模块未从系统 site-packages 加载")
        return False

if __name__ == "__main__":
    try:
        success = test_module_reload()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
