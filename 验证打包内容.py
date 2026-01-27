#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证打包后的 auto_dependency_updater.py 是否包含最新代码
"""

import sys
import os

def check_source_file():
    """检查源文件"""
    print("=" * 70)
    print("检查源文件")
    print("=" * 70)
    
    source_file = "videotrans/util/auto_dependency_updater.py"
    
    if not os.path.exists(source_file):
        print(f"❌ 源文件不存在: {source_file}")
        return False
    
    with open(source_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查关键字符串
    keywords = [
        "[INSTALL] 当前环境:",
        "[INSTALL] ✅ 检测到打包环境，使用 subprocess 方法...",
        "[INSTALL] shutil.which('python'):",
        "[INSTALL] ✅ 使用 Python:",
        "[INSTALL] 命令:",
        "[INSTALL] 返回码:",
    ]
    
    print(f"\n检查关键字符串:")
    all_found = True
    for keyword in keywords:
        if keyword in content:
            print(f"  ✅ 找到: {keyword}")
        else:
            print(f"  ❌ 未找到: {keyword}")
            all_found = False
    
    print()
    if all_found:
        print("✅ 源文件包含所有最新代码")
        return True
    else:
        print("❌ 源文件缺少某些代码")
        return False

def check_pyc_files():
    """检查并删除 .pyc 文件"""
    print("=" * 70)
    print("检查 .pyc 文件")
    print("=" * 70)
    
    pyc_files = []
    for root, dirs, files in os.walk("videotrans/util"):
        for file in files:
            if file.endswith('.pyc'):
                pyc_path = os.path.join(root, file)
                pyc_files.append(pyc_path)
    
    if pyc_files:
        print(f"\n找到 {len(pyc_files)} 个 .pyc 文件:")
        for pyc_file in pyc_files:
            print(f"  - {pyc_file}")
        
        print("\n删除这些文件...")
        for pyc_file in pyc_files:
            try:
                os.remove(pyc_file)
                print(f"  ✅ 已删除: {pyc_file}")
            except Exception as e:
                print(f"  ❌ 删除失败: {pyc_file} - {e}")
    else:
        print("\n✅ 没有找到 .pyc 文件")
    
    print()

def check_pycache_dirs():
    """检查并删除 __pycache__ 目录"""
    print("=" * 70)
    print("检查 __pycache__ 目录")
    print("=" * 70)
    
    pycache_dirs = []
    for root, dirs, files in os.walk("videotrans"):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            pycache_dirs.append(pycache_path)
    
    if pycache_dirs:
        print(f"\n找到 {len(pycache_dirs)} 个 __pycache__ 目录:")
        for pycache_dir in pycache_dirs:
            print(f"  - {pycache_dir}")
        
        print("\n删除这些目录...")
        import shutil
        for pycache_dir in pycache_dirs:
            try:
                shutil.rmtree(pycache_dir)
                print(f"  ✅ 已删除: {pycache_dir}")
            except Exception as e:
                print(f"  ❌ 删除失败: {pycache_dir} - {e}")
    else:
        print("\n✅ 没有找到 __pycache__ 目录")
    
    print()

def main():
    """主函数"""
    print("=" * 70)
    print("验证打包内容")
    print("=" * 70)
    print()
    
    # 1. 检查源文件
    source_ok = check_source_file()
    
    # 2. 检查并删除 .pyc 文件
    check_pyc_files()
    
    # 3. 检查并删除 __pycache__ 目录
    check_pycache_dirs()
    
    # 总结
    print("=" * 70)
    print("总结")
    print("=" * 70)
    
    if source_ok:
        print("✅ 源文件正确")
        print("✅ 已清理缓存文件")
        print("\n下一步:")
        print("1. 删除 build 和 dist 目录")
        print("2. 运行: python 完全自动构建脚本.py")
        print("3. 运行 EXE 并检查日志")
    else:
        print("❌ 源文件有问题")
        print("\n请检查 videotrans/util/auto_dependency_updater.py")
    
    print()

if __name__ == "__main__":
    main()
