#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试管理工具修复
验证 VideoTransAdmin 类定义问题是否已解决
"""

import sys
import os
from pathlib import Path

def test_admin_tools_gui():
    """测试admin_tools_gui.py是否可以正常导入"""
    print("🔍 测试admin_tools_gui.py导入...")
    
    try:
        # 添加当前目录到Python路径
        sys.path.insert(0, str(Path.cwd()))
        
        # 尝试导入admin_tools_gui模块
        import admin_tools_gui
        print("✅ admin_tools_gui.py 导入成功")
        
        # 检查VideoTransAdmin类是否存在
        if hasattr(admin_tools_gui, 'VideoTransAdmin'):
            print("✅ VideoTransAdmin类存在")
        else:
            print("❌ VideoTransAdmin类不存在")
            return False
        
        # 检查LocalServerManager类是否存在
        if hasattr(admin_tools_gui, 'LocalServerManager'):
            print("✅ LocalServerManager类存在")
        else:
            print("❌ LocalServerManager类不存在")
            return False
        
        # 尝试创建VideoTransAdmin实例
        try:
            admin_instance = admin_tools_gui.VideoTransAdmin()
            print("✅ VideoTransAdmin实例创建成功")
        except Exception as e:
            print(f"❌ VideoTransAdmin实例创建失败: {e}")
            return False
        
        # 尝试创建LocalServerManager实例
        try:
            server_manager = admin_tools_gui.LocalServerManager()
            print("✅ LocalServerManager实例创建成功")
        except Exception as e:
            print(f"❌ LocalServerManager实例创建失败: {e}")
            return False
        
        print("🎉 所有测试通过！")
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dist_files():
    """测试dist目录中的文件"""
    print("\n🔍 测试dist目录中的文件...")
    
    dist_dir = Path("dist/Mimi定制版2.0_安装包")
    
    # 检查文件是否存在
    files_to_check = [
        "admin_tools_gui.py",
        "admin_tools/admin_tools_gui.py",
        "Mimi管理工具2.0.exe",
        "Mimi定制版2.0.exe"
    ]
    
    for file_path in files_to_check:
        full_path = dist_dir / file_path
        if full_path.exists():
            print(f"✅ {file_path} 存在")
        else:
            print(f"❌ {file_path} 不存在")
            return False
    
    # 检查admin_tools_gui.py中是否包含必要的类
    admin_gui_path = dist_dir / "admin_tools_gui.py"
    if admin_gui_path.exists():
        with open(admin_gui_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if 'class VideoTransAdmin:' in content:
            print("✅ dist/admin_tools_gui.py 包含 VideoTransAdmin 类")
        else:
            print("❌ dist/admin_tools_gui.py 不包含 VideoTransAdmin 类")
            return False
            
        if 'class LocalServerManager:' in content:
            print("✅ dist/admin_tools_gui.py 包含 LocalServerManager 类")
        else:
            print("❌ dist/admin_tools_gui.py 不包含 LocalServerManager 类")
            return False
    
    print("🎉 dist目录文件测试通过！")
    return True

def main():
    """主函数"""
    print("Mimi定制版 2.0 管理工具修复测试")
    print("=" * 50)
    
    # 测试源代码
    source_test = test_admin_tools_gui()
    
    # 测试dist文件
    dist_test = test_dist_files()
    
    print("\n" + "=" * 50)
    if source_test and dist_test:
        print("🎉 所有测试通过！管理工具修复成功！")
        print("💡 现在可以运行管理工具了")
        return True
    else:
        print("❌ 部分测试失败，需要进一步修复")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 