#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整诊断脚本 - 找出 edge-tts 自动更新失败的真正原因
"""

import sys
import os
import subprocess
import shutil

def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def diagnose_environment():
    """诊断环境"""
    print_section("1. 环境诊断")
    
    print(f"sys.executable: {sys.executable}")
    print(f"frozen: {getattr(sys, 'frozen', False)}")
    print(f"Python version: {sys.version}")
    print()

def diagnose_python_exe():
    """诊断 python.exe"""
    print_section("2. 查找 python.exe")
    
    # 方法1: shutil.which
    python_exe = shutil.which("python")
    if python_exe:
        print(f"✅ shutil.which('python'): {python_exe}")
    else:
        print(f"❌ shutil.which('python'): 未找到")
    
    # 方法2: 常见路径
    print("\n检查常见路径:")
    possible_paths = [
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
        r"C:\Python311\python.exe",
        r"C:\Python310\python.exe",
        r"C:\Python39\python.exe",
    ]
    
    for path in possible_paths:
        exists = os.path.exists(path)
        status = "✅" if exists else "❌"
        print(f"  {status} {path}")
    
    # 方法3: where python (Windows)
    print("\nwhere python:")
    try:
        result = subprocess.run(
            ["where", "python"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            for line in result.stdout.strip().split('\n'):
                print(f"  ✅ {line}")
        else:
            print(f"  ❌ 未找到")
    except Exception as e:
        print(f"  ❌ 错误: {e}")
    
    print()
    return python_exe

def diagnose_pip_install(python_exe):
    """诊断 pip install"""
    print_section("3. 测试 pip install")
    
    if not python_exe:
        print("❌ 无法测试，python.exe 未找到")
        return False
    
    # 卸载
    print("步骤1: 卸载 edge-tts")
    result = subprocess.run(
        [python_exe, "-m", "pip", "uninstall", "edge-tts", "-y"],
        capture_output=True, text=True, timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    print(f"  返回码: {result.returncode}")
    if result.stdout:
        print(f"  stdout: {result.stdout[:200]}")
    if result.stderr:
        print(f"  stderr: {result.stderr[:200]}")
    
    # 安装
    print("\n步骤2: 安装 edge-tts==7.2.7")
    print(f"  命令: {python_exe} -m pip install edge-tts==7.2.7")
    result = subprocess.run(
        [python_exe, "-m", "pip", "install", "edge-tts==7.2.7",
         "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
         "--upgrade", "--disable-pip-version-check"],
        capture_output=True, text=True, timeout=120,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    print(f"  返回码: {result.returncode}")
    print(f"  stdout: {result.stdout}")
    if result.stderr:
        print(f"  stderr: {result.stderr}")
    
    if result.returncode != 0:
        print("  ❌ 安装失败")
        return False
    
    print("  ✅ 安装成功")
    
    # 验证
    print("\n步骤3: 验证安装 (pip show)")
    result = subprocess.run(
        [python_exe, "-m", "pip", "show", "edge-tts"],
        capture_output=True, text=True, timeout=10,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    print(f"  返回码: {result.returncode}")
    if result.returncode == 0:
        print("  ✅ 验证成功")
        print(f"  输出:\n{result.stdout}")
        return True
    else:
        print("  ❌ 验证失败")
        print(f"  stderr: {result.stderr}")
        return False

def diagnose_import():
    """诊断导入"""
    print_section("4. 测试导入")
    
    # 获取 site-packages
    print("步骤1: 获取 site-packages 路径")
    python_exe = shutil.which("python")
    if not python_exe:
        print("❌ 无法获取，python.exe 未找到")
        return False
    
    result = subprocess.run(
        [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
        capture_output=True, text=True, timeout=5,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    if result.returncode == 0:
        site_packages = result.stdout.strip()
        print(f"  ✅ site-packages: {site_packages}")
        
        # 添加到 sys.path
        if site_packages not in sys.path:
            sys.path.insert(0, site_packages)
            print(f"  ✅ 已添加到 sys.path[0]")
        else:
            print(f"  ℹ️ 已在 sys.path 中")
    else:
        print(f"  ❌ 获取失败: {result.stderr}")
        return False
    
    # 删除旧模块
    print("\n步骤2: 删除旧模块")
    modules_to_remove = [key for key in list(sys.modules.keys()) if key.startswith('edge_tts')]
    print(f"  找到 {len(modules_to_remove)} 个模块")
    for module_name in modules_to_remove:
        del sys.modules[module_name]
        print(f"    - 已删除: {module_name}")
    
    # 导入
    print("\n步骤3: 导入 edge_tts")
    try:
        import edge_tts
        print(f"  ✅ 导入成功")
        print(f"  模块路径: {edge_tts.__file__}")
        
        # 获取版本
        try:
            version = edge_tts.__version__
        except AttributeError:
            try:
                from importlib.metadata import version as get_version
                version = get_version('edge-tts')
            except Exception:
                version = "Unknown"
        
        print(f"  版本: {version}")
        
        # 检查 Communicate
        if hasattr(edge_tts, 'Communicate'):
            print(f"  ✅ Communicate 存在")
        else:
            print(f"  ❌ Communicate 不存在")
            print(f"  可用属性: {dir(edge_tts)[:10]}")
        
        return version == "7.2.7"
        
    except Exception as e:
        print(f"  ❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def diagnose_sys_path():
    """诊断 sys.path"""
    print_section("5. sys.path 诊断")
    
    print("前10个路径:")
    for i, path in enumerate(sys.path[:10]):
        print(f"  [{i}] {path}")
    
    print()

def main():
    """主函数"""
    print("=" * 70)
    print("  Edge TTS 自动更新完整诊断")
    print("=" * 70)
    
    # 1. 环境诊断
    diagnose_environment()
    
    # 2. 查找 python.exe
    python_exe = diagnose_python_exe()
    
    # 3. 测试 pip install
    install_success = diagnose_pip_install(python_exe)
    
    # 4. 测试导入
    if install_success:
        import_success = diagnose_import()
    else:
        import_success = False
    
    # 5. sys.path 诊断
    diagnose_sys_path()
    
    # 总结
    print_section("总结")
    print(f"python.exe 找到: {'✅' if python_exe else '❌'}")
    print(f"pip install 成功: {'✅' if install_success else '❌'}")
    print(f"导入成功: {'✅' if import_success else '❌'}")
    print()
    
    if python_exe and install_success and import_success:
        print("✅ 所有测试通过！")
        print("   问题可能在于:")
        print("   1. 构建脚本没有正确打包 auto_dependency_updater.py")
        print("   2. 打包后的代码与源代码不一致")
        print("   3. 运行时环境与测试环境不同")
    else:
        print("❌ 测试失败！")
        if not python_exe:
            print("   问题: 无法找到 python.exe")
            print("   解决: 确保 Python 在 PATH 中")
        elif not install_success:
            print("   问题: pip install 失败")
            print("   解决: 检查网络连接和 pip 配置")
        elif not import_success:
            print("   问题: 导入失败")
            print("   解决: 检查 site-packages 路径和模块完整性")
    
    print()

if __name__ == "__main__":
    main()
