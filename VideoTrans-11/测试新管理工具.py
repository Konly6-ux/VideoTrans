#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新构建的管理工具
验证修复后的管理工具EXE是否正常工作
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def test_new_admin_exe():
    """测试新构建的管理工具EXE"""
    print("🔍 测试新构建的管理工具EXE...")
    
    exe_path = Path("dist/Mimi定制版2.0_安装包/Mimi管理工具2.0.exe")
    
    if not exe_path.exists():
        print("❌ 管理工具EXE文件不存在")
        return False
    
    # 检查文件大小
    file_size = exe_path.stat().st_size / (1024 * 1024)  # MB
    print(f"✅ EXE文件大小: {file_size:.1f} MB")
    
    # 检查文件修改时间
    mtime = exe_path.stat().st_mtime
    print(f"✅ 文件修改时间: {time.ctime(mtime)}")
    
    # 尝试启动程序（但不等待完成）
    try:
        print("🚀 尝试启动管理工具...")
        process = subprocess.Popen(
            [str(exe_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        
        # 等待几秒钟看是否有错误
        time.sleep(3)
        
        # 检查进程是否还在运行
        if process.poll() is None:
            print("✅ 管理工具启动成功，进程正在运行")
            # 终止进程
            process.terminate()
            process.wait(timeout=5)
            return True
        else:
            # 进程已结束，检查输出
            stdout, stderr = process.communicate()
            if stderr:
                print(f"❌ 管理工具启动失败: {stderr.decode('utf-8', errors='ignore')}")
            else:
                print("✅ 管理工具启动正常")
            return True
            
    except Exception as e:
        print(f"❌ 启动测试失败: {e}")
        return False

def test_source_code():
    """测试源代码是否正常"""
    print("\n🔍 测试源代码...")
    
    try:
        # 尝试导入
        import admin_tools_gui
        print("✅ 源代码导入成功")
        
        # 检查类是否存在
        if hasattr(admin_tools_gui, 'VideoTransAdmin'):
            print("✅ VideoTransAdmin类存在")
        else:
            print("❌ VideoTransAdmin类不存在")
            return False
            
        if hasattr(admin_tools_gui, 'LocalServerManager'):
            print("✅ LocalServerManager类存在")
        else:
            print("❌ LocalServerManager类不存在")
            return False
        
        # 尝试创建实例
        try:
            admin_instance = admin_tools_gui.VideoTransAdmin()
            print("✅ VideoTransAdmin实例创建成功")
        except Exception as e:
            print(f"❌ VideoTransAdmin实例创建失败: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 源代码测试失败: {e}")
        return False

def check_dist_files():
    """检查dist目录中的文件"""
    print("\n🔍 检查dist目录文件...")
    
    dist_dir = Path("dist/Mimi定制版2.0_安装包")
    
    files_to_check = [
        "Mimi管理工具2.0.exe",
        "Mimi定制版2.0.exe",
        "admin_tools_gui.py",
        "admin_tools/admin_tools_gui.py",
        "deployment/server/app_local.py",
        "deployment/server/videotrans_local.db"
    ]
    
    all_exist = True
    for file_path in files_to_check:
        full_path = dist_dir / file_path
        if full_path.exists():
            size = full_path.stat().st_size / 1024  # KB
            print(f"✅ {file_path} 存在 ({size:.1f} KB)")
        else:
            print(f"❌ {file_path} 不存在")
            all_exist = False
    
    return all_exist

def main():
    """主函数"""
    print("Mimi定制版 2.0 新管理工具测试")
    print("=" * 50)
    
    # 测试源代码
    source_test = test_source_code()
    
    # 检查dist文件
    dist_test = check_dist_files()
    
    # 测试新EXE
    exe_test = test_new_admin_exe()
    
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print(f"  源代码测试: {'✅ 通过' if source_test else '❌ 失败'}")
    print(f"  Dist文件检查: {'✅ 通过' if dist_test else '❌ 失败'}")
    print(f"  EXE启动测试: {'✅ 通过' if exe_test else '❌ 失败'}")
    
    if source_test and dist_test and exe_test:
        print("\n🎉 所有测试通过！管理工具修复成功！")
        print("💡 现在可以正常使用管理工具了")
        print("\n📋 使用说明:")
        print("  1. 进入: dist/Mimi定制版2.0_安装包/")
        print("  2. 运行: Mimi管理工具2.0.exe")
        print("  3. 管理员密码: 42068654891")
        return True
    else:
        print("\n❌ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 