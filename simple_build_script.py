#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的构建脚本 - 分别构建两个可执行文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_admin_tool():
    """构建管理工具"""
    print("🔨 构建管理工具...")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--console",  # 使用控制台模式，更稳定
        "--name=VideoTrans_Admin",
        "--distpath=build_output",
        "admin_tools.py"
    ]
    
    try:
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True)
        print("[OK] 管理工具构建成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] 管理工具构建失败: {e}")
        return False

def build_main_program():
    """构建主程序"""
    print("🔨 构建主程序...")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--console",  # 改为控制台模式，更稳定
        "--name=VideoTrans",
        "--distpath=build_output",
        "sp.py"
    ]
    
    try:
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True)
        print("[OK] 主程序构建成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] 主程序构建失败: {e}")
        return False

def create_server_startup_script(output_dir):
    """在构建输出目录中创建启动服务器的脚本"""
    print("[NOTE] 创建启动服务器脚本...")
    
    script_content = '''@echo off
chcp 65001 >nul
echo ========================================
echo    VideoTrans 本地授权服务器启动器
echo ========================================
echo.
echo 正在启动本地授权服务器...
echo.

cd /d "%~dp0"

REM 检查Python是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 错误: 未找到Python环境
    echo 请确保已安装Python并添加到系统PATH中
    pause
    exit /b 1
)

REM 检查服务器脚本是否存在
if not exist "deployment\\server\\app_local.py" (
    echo [ERROR] 错误: 未找到授权服务器脚本
    echo 请确保将完整的VideoTrans项目文件夹与此可执行文件放在同一目录
    echo 或者将 deployment\\server\\app_local.py 文件复制到相应位置
    pause
    exit /b 1
)

echo [OK] 环境检查通过
echo.
echo [START] 启动授权服务器...
echo.
echo 服务器将在以下地址运行:
echo   - http://localhost:5000
echo   - http://127.0.0.1:5000
echo.
echo [TIP] 提示: 服务器启动后，您可以运行 VideoTrans_Admin.exe 进行管理
echo [TIP] 提示: 按 Ctrl+C 可以停止服务器
echo [TIP] 注意: 请确保端口5000未被其他程序占用
echo.
echo ========================================
echo.

REM 启动服务器
python deployment\\server\\app_local.py

echo.
echo 服务器已停止
pause'''
    
    script_path = output_dir / "start_license_server.bat"
    try:
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        print(f"[OK] 启动脚本已创建: {script_path}")
        return True
    except Exception as e:
        print(f"[ERROR] 创建启动脚本失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("[START] 简化构建脚本")
    print("=" * 50)
    
    # 创建输出目录
    output_dir = Path("build_output")
    output_dir.mkdir(exist_ok=True)
    
    # 构建管理工具
    if not build_admin_tool():
        return False
    
    print("\n" + "-" * 30)
    
    # 构建主程序
    if not build_main_program():
        return False
    
    print("\n" + "-" * 30)
    
    # 创建启动服务器脚本
    if not create_server_startup_script(output_dir):
        return False
    
    print("\n" + "=" * 50)
    print("[SUCCESS] 构建完成!")
    print("=" * 50)
    
    # 显示生成的文件
    for exe_file in output_dir.glob("*.exe"):
        size = exe_file.stat().st_size / (1024 * 1024)  # MB
        print(f"📄 {exe_file.name} ({size:.2f} MB)")
    
    # 显示脚本文件
    script_file = output_dir / "start_license_server.bat"
    if script_file.exists():
        print(f"📄 {script_file.name}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n[OK] 构建成功完成!")
        else:
            print("\n[ERROR] 构建失败")
        input("\n按回车键退出...")
    except Exception as e:
        print(f"\n[ERROR] 构建异常: {e}")
        input("\n按回车键退出...")