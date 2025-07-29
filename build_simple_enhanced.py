#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 简化增强版构建脚本
只构建核心组件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def print_step(step_num, total_steps, message):
    """打印构建步骤"""
    print(f"\n[{step_num}/{total_steps}] {message}")
    print("=" * 50)

def build_executable(script_name, exe_name, console=True):
    """构建可执行文件"""
    try:
        cmd = [
            "python", "-m", "PyInstaller",
            "--onefile",
            "--console" if console else "--noconsole",
            f"--name={exe_name}",
            f"--distpath=build_output",
            script_name
        ]
        
        print(f"🔨 构建: {exe_name}")
        print(f"命令: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"[OK] {exe_name} 构建成功")
            return True
        else:
            print(f"[ERROR] {exe_name} 构建失败")
            print(f"错误: {result.stderr[-500:]}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 构建 {exe_name} 异常: {e}")
        return False

def copy_resources():
    """复制资源文件"""
    try:
        # 复制videotrans目录
        if os.path.exists("videotrans"):
            if os.path.exists("build_output/videotrans"):
                shutil.rmtree("build_output/videotrans")
            shutil.copytree("videotrans", "build_output/videotrans")
            print("[OK] videotrans目录已复制")
        
        # 复制启动脚本
        if os.path.exists("start_license_server.bat"):
            shutil.copy2("start_license_server.bat", "build_output/start_license_server.bat")
            print("[OK] 启动脚本已复制")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 复制资源失败: {e}")
        return False

def create_startup_script():
    """创建启动脚本"""
    script_content = '''@echo off
chcp 65001 > nul 2>&1
echo.
echo ========================================
echo    VideoTrans 增强版启动器
echo ========================================
echo.
echo [START] 正在启动 VideoTrans...
echo.

REM 检查服务器状态
echo [SEARCH] 检查授权服务器...
curl -s http://localhost:5000/api/v1/health > nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN]  服务器未运行，正在启动...
    start "License Server" /min VideoTrans_LicenseServer.exe
    echo ⏳ 等待服务器启动...
    timeout /t 3 /nobreak > nul
) else (
    echo [OK] 服务器已运行
)

echo.
echo [CINEMA] 启动主程序...
start "VideoTrans" VideoTrans_Enhanced.exe

echo.
echo [OK] 启动完成！
echo.
pause
'''
    
    with open("build_output/启动VideoTrans.bat", "w", encoding="utf-8") as f:
        f.write(script_content)
    
    print("[OK] 启动脚本已创建")

def create_readme():
    """创建说明文档"""
    readme_content = """# VideoTrans 增强版

## [START] 快速开始

1. 双击 `启动VideoTrans.bat` 一键启动
2. 或者手动启动：
   - 先运行 `VideoTrans_LicenseServer.exe`
   - 再运行 `VideoTrans_Enhanced.exe`

## 📁 文件说明

- `VideoTrans_Enhanced.exe` - 增强版主程序
- `VideoTrans_Admin.exe` - GUI管理工具
- `VideoTrans_LicenseServer.exe` - 授权服务器
- `启动VideoTrans.bat` - 一键启动脚本
- `videotrans/` - 程序资源目录

## ✨ 新功能

- [AIM] 启动加载动画
- 🟢 服务器状态指示器
- [TOOLS] GUI管理界面
- [START] 一键启动脚本

## 🔑 测试卡密

- 7天: TEST7D001-TEST7D010
- 30天: TEST30D001-TEST30D010
- 90天: TEST90D001-TEST90D005
- 365天: TEST365D001-TEST365D003

---
VideoTrans 增强版 - 更好的用户体验
"""
    
    with open("build_output/README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print("[OK] 说明文档已创建")

def main():
    """主构建函数"""
    print("[START] VideoTrans 简化增强版构建")
    print("=" * 50)
    
    total_steps = 7
    
    # 步骤1：清理构建目录
    print_step(1, total_steps, "清理构建目录")
    if os.path.exists("build_output"):
        try:
            shutil.rmtree("build_output")
        except:
            print("[WARN] 清理目录时遇到问题，继续构建")
    os.makedirs("build_output", exist_ok=True)
    
    # 步骤2：构建GUI管理工具
    print_step(2, total_steps, "构建GUI管理工具")
    if not build_executable("admin_tools_gui.py", "VideoTrans_Admin", console=False):
        print("[WARN] 管理工具构建失败，继续其他组件")
    
    # 步骤3：构建授权服务器
    print_step(3, total_steps, "构建授权服务器")
    if not build_executable("deployment/server/app_local.py", "VideoTrans_LicenseServer", console=True):
        print("[WARN] 授权服务器构建失败，继续其他组件")
    
    # 步骤4：构建增强版主程序（简化版）
    print_step(4, total_steps, "构建增强版主程序")
    if not build_executable("enhanced_main_with_server_status.py", "VideoTrans_Enhanced", console=False):
        print("[WARN] 主程序构建失败，使用原版")
        # 尝试构建原版主程序
        if not build_executable("sp.py", "VideoTrans", console=False):
            print("[ERROR] 原版主程序也构建失败")
    
    # 步骤5：复制资源文件
    print_step(5, total_steps, "复制资源文件")
    copy_resources()
    
    # 步骤6：创建启动脚本
    print_step(6, total_steps, "创建启动脚本")
    create_startup_script()
    create_readme()
    
    # 步骤7：验证结果
    print_step(7, total_steps, "验证构建结果")
    
    files_to_check = [
        "VideoTrans_Admin.exe",
        "VideoTrans_LicenseServer.exe",
        "启动VideoTrans.bat",
        "README.md"
    ]
    
    # 检查主程序
    if os.path.exists("build_output/VideoTrans_Enhanced.exe"):
        files_to_check.insert(0, "VideoTrans_Enhanced.exe")
    elif os.path.exists("build_output/VideoTrans.exe"):
        files_to_check.insert(0, "VideoTrans.exe")
    
    print("\n📁 构建结果:")
    success_count = 0
    for file_name in files_to_check:
        file_path = f"build_output/{file_name}"
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"[OK] {file_name} ({file_size:,} 字节)")
            success_count += 1
        else:
            print(f"[ERROR] 缺少: {file_name}")
    
    print(f"\n[STATS] 构建统计: {success_count}/{len(files_to_check)} 个文件成功")
    
    if success_count >= 3:  # 至少有3个核心文件
        print("\n[SUCCESS] 构建基本成功！")
        print("\n[START] 使用方法:")
        print("   1. 双击 '启动VideoTrans.bat'")
        print("   2. 或手动启动各个exe文件")
        print("\n📁 输出目录: build_output/")
        return True
    else:
        print("\n[ERROR] 构建未完全成功")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎊 构建完成！")
        else:
            print("\n💥 构建部分失败")
    except KeyboardInterrupt:
        print("\n[WARN] 构建被中断")
    except Exception as e:
        print(f"\n💥 构建异常: {e}")