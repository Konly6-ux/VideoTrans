#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查 EXE 中是否包含 auto_dependency_updater.py
"""

import os
import sys

def check_build_toc():
    """检查 build 目录中的 .toc 文件"""
    print("=" * 70)
    print("检查 build 目录")
    print("=" * 70)
    
    if not os.path.exists("build"):
        print("❌ build 目录不存在")
        return
    
    # 查找 .toc 文件
    toc_files = []
    for root, dirs, files in os.walk("build"):
        for file in files:
            if file.endswith('.toc'):
                toc_files.append(os.path.join(root, file))
    
    if not toc_files:
        print("❌ 未找到 .toc 文件")
        return
    
    print(f"找到 {len(toc_files)} 个 .toc 文件\n")
    
    # 检查每个 .toc 文件
    for toc_file in toc_files:
        print(f"检查: {toc_file}")
        try:
            with open(toc_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 查找 auto_dependency_updater
            if 'auto_dependency_updater' in content:
                print("  ✅ 包含 auto_dependency_updater")
                
                # 提取相关行
                lines = content.split('\n')
                for line in lines:
                    if 'auto_dependency_updater' in line:
                        print(f"    {line[:100]}")
            else:
                print("  ❌ 不包含 auto_dependency_updater")
        except Exception as e:
            print(f"  ❌ 读取失败: {e}")
        
        print()

def check_spec_file():
    """检查 spec 文件"""
    print("=" * 70)
    print("检查 spec 文件")
    print("=" * 70)
    
    # 查找 .spec 文件
    spec_files = [f for f in os.listdir('.') if f.endswith('.spec')]
    
    if not spec_files:
        print("❌ 未找到 .spec 文件")
        print("💡 PyInstaller 可能使用了临时 spec 文件")
        return
    
    print(f"找到 {len(spec_files)} 个 .spec 文件\n")
    
    for spec_file in spec_files:
        print(f"检查: {spec_file}")
        try:
            with open(spec_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找 auto_dependency_updater
            if 'auto_dependency_updater' in content:
                print("  ✅ 包含 auto_dependency_updater")
            else:
                print("  ❌ 不包含 auto_dependency_updater")
            
            # 查找 videotrans/util
            if 'videotrans/util' in content or 'videotrans\\util' in content:
                print("  ✅ 包含 videotrans/util")
            else:
                print("  ❌ 不包含 videotrans/util")
        except Exception as e:
            print(f"  ❌ 读取失败: {e}")
        
        print()

def check_dist_files():
    """检查 dist 目录"""
    print("=" * 70)
    print("检查 dist 目录")
    print("=" * 70)
    
    if not os.path.exists("dist"):
        print("❌ dist 目录不存在")
        return
    
    # 查找 EXE 文件
    exe_files = []
    for file in os.listdir("dist"):
        if file.endswith('.exe'):
            exe_files.append(file)
    
    if not exe_files:
        print("❌ 未找到 EXE 文件")
        return
    
    print(f"找到 {len(exe_files)} 个 EXE 文件\n")
    
    for exe_file in exe_files:
        exe_path = os.path.join("dist", exe_file)
        print(f"文件: {exe_file}")
        print(f"  大小: {os.path.getsize(exe_path) / (1024*1024):.2f} MB")
        print(f"  修改时间: {os.path.getmtime(exe_path)}")
        
        # 检查是否有 videotrans 目录
        videotrans_dir = os.path.join("dist", "videotrans")
        if os.path.exists(videotrans_dir):
            print(f"  ✅ 存在 videotrans 目录")
            
            util_dir = os.path.join(videotrans_dir, "util")
            if os.path.exists(util_dir):
                print(f"  ✅ 存在 videotrans/util 目录")
                
                # 列出 util 目录中的文件
                util_files = os.listdir(util_dir)
                print(f"  📁 util 目录包含 {len(util_files)} 个文件:")
                for util_file in util_files[:10]:  # 只显示前10个
                    print(f"      - {util_file}")
                
                # 检查 auto_dependency_updater
                auto_dep_files = [f for f in util_files if 'auto_dependency_updater' in f]
                if auto_dep_files:
                    print(f"  ✅ 找到 auto_dependency_updater 文件:")
                    for f in auto_dep_files:
                        file_path = os.path.join(util_dir, f)
                        print(f"      - {f} ({os.path.getsize(file_path)} bytes)")
                else:
                    print(f"  ❌ 未找到 auto_dependency_updater 文件")
            else:
                print(f"  ❌ 不存在 videotrans/util 目录")
        else:
            print(f"  ❌ 不存在 videotrans 目录")
        
        print()

def main():
    """主函数"""
    print("=" * 70)
    print("检查 EXE 内容")
    print("=" * 70)
    print()
    
    check_spec_file()
    check_build_toc()
    check_dist_files()
    
    print("=" * 70)
    print("总结")
    print("=" * 70)
    print()
    print("如果 auto_dependency_updater 没有被包含:")
    print("1. 检查构建脚本中的 --add-data 参数")
    print("2. 检查 --hidden-import 参数")
    print("3. 删除 build 和 dist 目录后重新构建")
    print()

if __name__ == "__main__":
    main()
