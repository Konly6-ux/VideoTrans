#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复编码问题脚本
解决PyInstaller的编码错误并确保文件正确复制
"""

import os
import sys
import shutil
import subprocess
import time
import json
import zipfile
from pathlib import Path
from datetime import datetime

class EncodingFixer:
    """编码修复器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        self.temp_dir = self.project_root / "temp_build"
        
    def fix_subprocess_encoding(self):
        """修复subprocess的编码问题"""
        print("🔧 修复subprocess编码问题...")
        
        # 修改增强打包脚本中的subprocess调用
        enhanced_script_path = self.project_root / "增强打包脚本.py"
        if not enhanced_script_path.exists():
            print("❌ 增强打包脚本不存在")
            return False
        
        # 读取文件内容
        with open(enhanced_script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换subprocess.run调用，添加编码参数
        old_subprocess_call = '''result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')'''
        new_subprocess_call = '''result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')'''
        
        if old_subprocess_call in content:
            content = content.replace(old_subprocess_call, new_subprocess_call)
            print("✅ 修复subprocess编码参数")
        
        # 写回文件
        with open(enhanced_script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ subprocess编码问题已修复")
        return True
    
    def verify_exe_files(self):
        """验证EXE文件"""
        print("🔍 验证EXE文件...")
        
        main_exe = self.dist_dir / "Mimi定制版2.0.exe"
        admin_exe = self.dist_dir / "Mimi管理工具2.0.exe"
        
        if main_exe.exists():
            size_mb = main_exe.stat().st_size / (1024 * 1024)
            print(f"✅ 主程序EXE存在: {size_mb:.1f} MB")
        else:
            print("❌ 主程序EXE不存在")
            return False
        
        if admin_exe.exists():
            size_mb = admin_exe.stat().st_size / (1024 * 1024)
            print(f"✅ 管理工具EXE存在: {size_mb:.1f} MB")
        else:
            print("❌ 管理工具EXE不存在")
            return False
        
        return True
    
    def copy_essential_files_to_dist(self):
        """复制必需文件到dist目录"""
        print("📁 复制必需文件到dist目录...")
        
        # 创建安装包目录
        install_dir = self.dist_dir / "Mimi定制版2.0_安装包"
        install_dir.mkdir(exist_ok=True)
        
        # 复制EXE文件
        main_exe = self.dist_dir / "Mimi定制版2.0.exe"
        admin_exe = self.dist_dir / "Mimi管理工具2.0.exe"
        
        if main_exe.exists():
            shutil.copy2(main_exe, install_dir / "Mimi定制版2.0.exe")
            print("✅ 复制主程序EXE")
        
        if admin_exe.exists():
            shutil.copy2(admin_exe, install_dir / "Mimi管理工具2.0.exe")
            print("✅ 复制管理工具EXE")
        
        # 复制必需目录
        essential_dirs = ["deployment", "models", "ffmpeg"]
        for dir_name in essential_dirs:
            src_dir = self.project_root / dir_name
            dst_dir = install_dir / dir_name
            
            if src_dir.exists():
                if dst_dir.exists():
                    shutil.rmtree(dst_dir)
                shutil.copytree(src_dir, dst_dir)
                print(f"✅ 复制目录: {dir_name}")
            else:
                print(f"⚠️ 目录不存在: {dir_name}")
        
        # 复制必需文件
        essential_files = [
            "version.json",
            "使用说明.txt",
            "icon.ico",
            "logo_banner.png",
            "logo_icon.png",
            "logo_large.png",
            "logo_medium.png",
            "logo_small.png",
            "splash_screen.png"
        ]
        
        for file_name in essential_files:
            src_file = self.project_root / file_name
            if src_file.exists():
                shutil.copy2(src_file, install_dir / file_name)
                print(f"✅ 复制文件: {file_name}")
            else:
                print(f"⚠️ 文件不存在: {file_name}")
        
        # 复制videotrans目录（关键）
        videotrans_src = self.project_root / "videotrans"
        videotrans_dst = install_dir / "videotrans"
        
        if videotrans_src.exists():
            if videotrans_dst.exists():
                shutil.rmtree(videotrans_dst)
            shutil.copytree(videotrans_src, videotrans_dst)
            print("✅ 复制videotrans目录")
        else:
            print("❌ videotrans目录不存在")
            return False
        
        # 创建admin_tools模块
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
        
        # 复制admin_tools_gui.py
        admin_gui_src = self.project_root / "admin_tools_gui.py"
        if admin_gui_src.exists():
            shutil.copy2(admin_gui_src, admin_tools_dir / "admin_tools_gui.py")
            shutil.copy2(admin_gui_src, install_dir / "admin_tools_gui.py")
            print("✅ 复制admin_tools_gui.py")
        
        print("✅ 必需文件复制完成")
        return True
    
    def create_test_scripts(self):
        """创建测试脚本"""
        print("📝 创建测试脚本...")
        
        install_dir = self.dist_dir / "Mimi定制版2.0_安装包"
        
        # 创建主程序测试脚本
        main_test_script = '''@echo off
chcp 65001 >nul
title 测试Mimi定制版2.0主程序

echo.
echo ========================================
echo    测试Mimi定制版2.0主程序
echo ========================================
echo.

cd /d "%~dp0"

echo 🔍 检查文件完整性...
if exist "videotrans\\language\\zh.json" (
    echo ✅ videotrans/language目录存在
) else (
    echo ❌ videotrans/language目录缺失
    pause
    exit /b 1
)

if exist "deployment\\server\\app_local.py" (
    echo ✅ 授权服务器文件存在
) else (
    echo ❌ 授权服务器文件缺失
    pause
    exit /b 1
)

echo.
echo 🚀 启动授权服务器...
cd deployment\\server
start "Mimi授权服务器" cmd /c "python app_local.py"
echo ✅ 授权服务器已启动（后台运行）

echo.
echo ⏳ 等待服务器启动...
timeout /t 3 /nobreak >nul

echo.
echo 🎯 测试主程序...
cd ..\\..
echo 正在启动主程序，请观察是否还有错误...
"Mimi定制版2.0.exe"

echo.
echo 主程序测试完成
pause
'''
        
        with open(install_dir / "测试主程序.bat", "w", encoding="utf-8") as f:
            f.write(main_test_script)
        
        # 创建管理工具测试脚本
        admin_test_script = '''@echo off
chcp 65001 >nul
title 测试Mimi管理工具2.0

echo.
echo ========================================
echo    测试Mimi管理工具2.0
echo ========================================
echo.

cd /d "%~dp0"

echo 🔍 检查管理工具文件...
if exist "admin_tools\\__init__.py" (
    echo ✅ admin_tools模块存在
) else (
    echo ❌ admin_tools模块缺失
    pause
    exit /b 1
)

if exist "admin_tools\\admin_tools_gui.py" (
    echo ✅ admin_tools_gui.py存在
) else (
    echo ❌ admin_tools_gui.py缺失
    pause
    exit /b 1
)

echo.
echo 🚀 启动授权服务器...
cd deployment\\server
start "Mimi授权服务器" cmd /c "python app_local.py"
echo ✅ 授权服务器已启动（后台运行）

echo.
echo ⏳ 等待服务器启动...
timeout /t 3 /nobreak >nul

echo.
echo 🎯 测试管理工具...
cd ..\\..
echo 正在启动管理工具，请观察是否还有错误...
echo 管理员密码: 42068654891
"Mimi管理工具2.0.exe"

echo.
echo 管理工具测试完成
pause
'''
        
        with open(install_dir / "测试管理工具.bat", "w", encoding="utf-8") as f:
            f.write(admin_test_script)
        
        print("✅ 测试脚本创建完成")
    
    def create_quick_start_script(self):
        """创建快速启动脚本"""
        print("📝 创建快速启动脚本...")
        
        install_dir = self.dist_dir / "Mimi定制版2.0_安装包"
        
        quick_start_script = '''@echo off
chcp 65001 >nul
title Mimi定制版2.0 快速启动

echo.
echo ========================================
echo    Mimi定制版2.0 快速启动
echo ========================================
echo.

cd /d "%~dp0"

echo 🚀 启动授权服务器...
cd deployment\\server
start "Mimi授权服务器" cmd /c "python app_local.py"
echo ✅ 授权服务器已启动

echo.
echo ⏳ 等待服务器启动...
timeout /t 3 /nobreak >nul

echo.
echo 🎯 启动主程序...
cd ..\\..
start "" "Mimi定制版2.0.exe"
echo ✅ 主程序已启动

echo.
echo 💡 提示:
echo    - 管理员密码: 42068654891
echo    - 如需管理工具，请运行: 测试管理工具.bat
echo    - 服务器地址: http://localhost:5000
echo.
echo 程序启动完成！
pause
'''
        
        with open(install_dir / "快速启动.bat", "w", encoding="utf-8") as f:
            f.write(quick_start_script)
        
        print("✅ 快速启动脚本创建完成")
    
    def run_fix(self):
        """运行修复流程"""
        print("🚀 开始修复编码问题...")
        print("=" * 50)
        
        try:
            # 1. 验证EXE文件
            if not self.verify_exe_files():
                print("❌ EXE文件验证失败")
                return False
            
            # 2. 修复subprocess编码问题
            if not self.fix_subprocess_encoding():
                print("❌ 编码问题修复失败")
                return False
            
            # 3. 复制必需文件到dist目录
            if not self.copy_essential_files_to_dist():
                print("❌ 文件复制失败")
                return False
            
            # 4. 创建测试脚本
            self.create_test_scripts()
            
            # 5. 创建快速启动脚本
            self.create_quick_start_script()
            
            print("=" * 50)
            print("🎉 修复完成！")
            print("📋 修复内容:")
            print("   ✅ 修复subprocess编码问题")
            print("   ✅ 复制必需文件到安装包")
            print("   ✅ 创建测试脚本")
            print("   ✅ 创建快速启动脚本")
            print()
            print("💡 使用说明:")
            print("   1. 进入: dist/Mimi定制版2.0_安装包/")
            print("   2. 运行: 快速启动.bat")
            print("   3. 或分别测试: 测试主程序.bat / 测试管理工具.bat")
            
            return True
            
        except Exception as e:
            print(f"❌ 修复过程中发生错误: {e}")
            import traceback
            traceback.print_exc()
            return False

def main():
    """主函数"""
    fixer = EncodingFixer()
    
    print("Mimi定制版 2.0 编码问题修复脚本")
    print("=" * 50)
    print("此脚本将解决编码问题并准备最终安装包")
    print("=" * 50)
    
    # 运行修复
    success = fixer.run_fix()
    
    if success:
        print("\n🎉 修复成功！")
        print("📦 现在可以使用修复后的安装包了")
    else:
        print("\n❌ 修复失败，请检查错误信息")

if __name__ == "__main__":
    main() 