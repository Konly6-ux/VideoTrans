#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复打包问题脚本
直接修复已构建的EXE文件，解决缺失文件问题
"""

import os
import sys
import shutil
import zipfile
import tempfile
from pathlib import Path

def extract_exe_to_temp(exe_path):
    """提取EXE文件到临时目录"""
    temp_dir = tempfile.mkdtemp(prefix="mimi_fix_")
    print(f"📁 创建临时目录: {temp_dir}")
    
    try:
        # 使用PyInstaller的extract功能
        import PyInstaller.utils.cliutils
        PyInstaller.utils.cliutils.extract_archive(exe_path, temp_dir)
        print(f"✅ EXE文件已提取到: {temp_dir}")
        return temp_dir
    except Exception as e:
        print(f"❌ 提取EXE文件失败: {e}")
        return None

def copy_missing_files(temp_dir):
    """复制缺失的文件到临时目录"""
    project_root = Path(__file__).parent.absolute()
    
    # 需要复制的关键目录和文件
    missing_items = [
        "videotrans/language/",
        "videotrans/styles/",
        "videotrans/prompts/",
        "videotrans/util/",
        "videotrans/task/",
        "videotrans/tts/",
        "videotrans/translator/",
        "videotrans/recognition/",
        "videotrans/separate/",
        "videotrans/configure/",
        "videotrans/gui/",
        "videotrans/component/",
        "videotrans/mainwin/",
        "videotrans/process/",
        "videotrans/winform/",
        "videotrans/ui/",
        "videotrans/license/",
        "videotrans/__init__.py",
        "videotrans/*.txt",
        "videotrans/*.ini"
    ]
    
    print("🔄 开始复制缺失文件...")
    
    for item in missing_items:
        source = project_root / item.replace("/*", "")
        target = Path(temp_dir) / item.replace("/*", "")
        
        if "*" in item:
            # 处理通配符
            pattern = item.replace("/*", "")
            source_dir = project_root / pattern
            if source_dir.exists():
                for file_path in source_dir.glob("*"):
                    if file_path.is_file():
                        target_file = Path(temp_dir) / pattern / file_path.name
                        target_file.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(file_path, target_file)
                        print(f"✅ 复制文件: {file_path.name}")
        else:
            if source.exists():
                if source.is_file():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                    print(f"✅ 复制文件: {item}")
                elif source.is_dir():
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.copytree(source, target)
                    print(f"✅ 复制目录: {item}")
            else:
                print(f"⚠️ 源文件不存在: {item}")

def create_admin_tools_module(temp_dir):
    """创建admin_tools模块"""
    admin_tools_dir = Path(temp_dir) / "admin_tools"
    admin_tools_dir.mkdir(exist_ok=True)
    
    # 创建__init__.py
    init_content = '''# -*- coding: utf-8 -*-
"""
Admin Tools Module
"""
'''
    with open(admin_tools_dir / "__init__.py", "w", encoding="utf-8") as f:
        f.write(init_content)
    
    # 复制admin_tools_gui.py
    source_gui = Path(__file__).parent / "admin_tools_gui.py"
    if source_gui.exists():
        shutil.copy2(source_gui, admin_tools_dir / "admin_tools_gui.py")
        print("✅ 复制admin_tools_gui.py")
    
    print("✅ 创建admin_tools模块")

def repack_exe(temp_dir, original_exe, new_exe_name):
    """重新打包EXE文件"""
    try:
        # 使用PyInstaller重新打包
        import PyInstaller.utils.cliutils
        
        # 创建新的spec文件
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{temp_dir}'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='{new_exe_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
'''
        
        spec_file = Path(temp_dir) / "fix.spec"
        with open(spec_file, "w", encoding="utf-8") as f:
            f.write(spec_content)
        
        # 重新打包
        import subprocess
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--clean", "--noconfirm",
            str(spec_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            # 移动新EXE文件
            new_exe = Path("dist") / new_exe_name
            if new_exe.exists():
                shutil.move(new_exe, original_exe.parent / new_exe_name)
                print(f"✅ 重新打包完成: {new_exe_name}")
                return True
        
        print(f"❌ 重新打包失败: {result.stderr}")
        return False
        
    except Exception as e:
        print(f"❌ 重新打包异常: {e}")
        return False

def fix_main_program():
    """修复主程序"""
    print("🔧 修复主程序...")
    
    exe_path = Path("dist/Mimi定制版2.0_安装包/Mimi定制版2.0.exe")
    if not exe_path.exists():
        print(f"❌ 主程序EXE不存在: {exe_path}")
        return False
    
    # 提取EXE
    temp_dir = extract_exe_to_temp(exe_path)
    if not temp_dir:
        return False
    
    try:
        # 复制缺失文件
        copy_missing_files(temp_dir)
        
        # 重新打包
        success = repack_exe(temp_dir, exe_path, "Mimi定制版2.0_fixed.exe")
        
        if success:
            print("✅ 主程序修复完成")
            return True
        else:
            print("❌ 主程序修复失败")
            return False
            
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)

def fix_admin_tool():
    """修复管理工具"""
    print("🔧 修复管理工具...")
    
    exe_path = Path("dist/Mimi定制版2.0_安装包/Mimi管理工具2.0.exe")
    if not exe_path.exists():
        print(f"❌ 管理工具EXE不存在: {exe_path}")
        return False
    
    # 提取EXE
    temp_dir = extract_exe_to_temp(exe_path)
    if not temp_dir:
        return False
    
    try:
        # 创建admin_tools模块
        create_admin_tools_module(temp_dir)
        
        # 复制缺失文件
        copy_missing_files(temp_dir)
        
        # 重新打包
        success = repack_exe(temp_dir, exe_path, "Mimi管理工具2.0_fixed.exe")
        
        if success:
            print("✅ 管理工具修复完成")
            return True
        else:
            print("❌ 管理工具修复失败")
            return False
            
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)

def create_simple_fix():
    """创建简单的修复方案 - 直接复制文件到安装包目录"""
    print("🔧 创建简单修复方案...")
    
    install_dir = Path("dist/Mimi定制版2.0_安装包")
    if not install_dir.exists():
        print("❌ 安装包目录不存在")
        return False
    
    project_root = Path(__file__).parent.absolute()
    
    # 复制videotrans目录
    videotrans_source = project_root / "videotrans"
    videotrans_target = install_dir / "videotrans"
    
    if videotrans_source.exists():
        if videotrans_target.exists():
            shutil.rmtree(videotrans_target)
        shutil.copytree(videotrans_source, videotrans_target)
        print("✅ 复制videotrans目录")
    
    # 复制admin_tools_gui.py
    admin_gui_source = project_root / "admin_tools_gui.py"
    admin_gui_target = install_dir / "admin_tools_gui.py"
    
    if admin_gui_source.exists():
        shutil.copy2(admin_gui_source, admin_gui_target)
        print("✅ 复制admin_tools_gui.py")
    
    # 创建admin_tools目录
    admin_tools_dir = install_dir / "admin_tools"
    admin_tools_dir.mkdir(exist_ok=True)
    
    # 创建__init__.py
    init_content = '''# -*- coding: utf-8 -*-
"""
Admin Tools Module
"""
'''
    with open(admin_tools_dir / "__init__.py", "w", encoding="utf-8") as f:
        f.write(init_content)
    
    # 复制admin_tools_gui.py到admin_tools目录
    if admin_gui_source.exists():
        shutil.copy2(admin_gui_source, admin_tools_dir / "admin_tools_gui.py")
        print("✅ 复制admin_tools_gui.py到admin_tools目录")
    
    print("✅ 简单修复完成")
    return True

def main():
    """主函数"""
    print("🚀 开始修复打包问题...")
    print("=" * 50)
    
    # 检查PyInstaller
    try:
        import PyInstaller
        print(f"✅ PyInstaller版本: {PyInstaller.__version__}")
    except ImportError:
        print("❌ PyInstaller未安装")
        return False
    
    # 选择修复方案
    print("请选择修复方案:")
    print("1. 简单修复 (推荐) - 直接复制文件到安装包目录")
    print("2. 完整修复 - 重新打包EXE文件")
    
    choice = input("请输入选择 (1/2): ").strip()
    
    if choice == "1":
        success = create_simple_fix()
    elif choice == "2":
        print("⚠️ 完整修复需要较长时间...")
        success1 = fix_main_program()
        success2 = fix_admin_tool()
        success = success1 and success2
    else:
        print("❌ 无效选择")
        return False
    
    if success:
        print("=" * 50)
        print("🎉 修复完成！")
        print("📋 修复内容:")
        print("   ✅ 复制videotrans目录结构")
        print("   ✅ 创建admin_tools模块")
        print("   ✅ 复制缺失的语言文件")
        print("   ✅ 复制缺失的样式文件")
        print()
        print("💡 使用说明:")
        print("   1. 运行修复后的EXE文件")
        print("   2. 如果仍有问题，请检查控制台输出")
        print("   3. 确保deployment/server目录存在")
    else:
        print("❌ 修复失败，请检查错误信息")

if __name__ == "__main__":
    main() 