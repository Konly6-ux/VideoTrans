#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 最终增强版构建脚本
包含所有UI/UX改进功能
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def print_step(step_num, total_steps, message):
    """打印构建步骤"""
    print(f"\n[{step_num}/{total_steps}] {message}")
    print("=" * 60)

def copy_directory_contents(src, dst):
    """复制目录内容"""
    try:
        if not os.path.exists(src):
            print(f"[WARN] 源目录不存在: {src}")
            return False
        
        # 确保目标目录存在
        os.makedirs(dst, exist_ok=True)
        
        # 复制所有内容
        for item in os.listdir(src):
            src_path = os.path.join(src, item)
            dst_path = os.path.join(dst, item)
            
            if os.path.isdir(src_path):
                shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
            else:
                shutil.copy2(src_path, dst_path)
        
        print(f"[OK] 成功复制: {src} -> {dst}")
        return True
        
    except Exception as e:
        print(f"[ERROR] 复制失败: {src} -> {dst}, 错误: {e}")
        return False

def build_executable(script_name, exe_name, additional_data=None):
    """构建可执行文件"""
    try:
        cmd = [
            "python", "-m", "PyInstaller",
            "--onefile",
            "--noconsole" if "server" not in exe_name.lower() else "--console",
            f"--name={exe_name}",
            f"--distpath=build_output"
        ]
        
        # 添加数据文件
        if additional_data:
            for data_item in additional_data:
                cmd.extend(["--add-data", data_item])
        
        # 添加隐藏导入
        hidden_imports = [
            "PySide6.QtCore",
            "PySide6.QtWidgets",
            "PySide6.QtGui",
            "requests",
            "sqlite3",
            "json",
            "pathlib"
        ]
        
        for imp in hidden_imports:
            cmd.extend(["--hidden-import", imp])
        
        cmd.append(script_name)
        
        print(f"🔨 构建命令: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"[OK] {exe_name} 构建成功")
            return True
        else:
            print(f"[ERROR] {exe_name} 构建失败")
            print(f"错误输出: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 构建 {exe_name} 时发生异常: {e}")
        return False

def create_enhanced_startup_script():
    """创建增强版启动脚本"""
    script_content = '''@echo off
chcp 65001 > nul 2>&1
echo.
echo ========================================
echo    VideoTrans 增强版启动器
echo ========================================
echo.
echo [START] 正在启动 VideoTrans...
echo.

REM 检查服务器是否需要启动
echo [SEARCH] 检查授权服务器状态...
curl -s http://localhost:5000/api/v1/health > nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN]  授权服务器未运行，正在启动...
    start "VideoTrans License Server" /min VideoTrans_LicenseServer.exe
    echo ⏳ 等待服务器启动...
    timeout /t 5 /nobreak > nul
) else (
    echo [OK] 授权服务器已运行
)

echo.
echo [CINEMA] 启动主程序...
start "VideoTrans Main" VideoTrans_Enhanced.exe

echo.
echo [OK] VideoTrans 已启动完成！
echo [TIP] 提示：可以关闭此窗口
echo.
pause
'''
    
    with open("build_output/启动VideoTrans.bat", "w", encoding="utf-8") as f:
        f.write(script_content)
    
    print("[OK] 增强版启动脚本已创建")

def create_readme():
    """创建使用说明"""
    readme_content = """# VideoTrans 增强版 - 使用指南

## [PACKAGE] 包含文件

### 主程序文件
- `VideoTrans_Enhanced.exe` - 增强版主程序（包含服务器状态指示器和加载动画）
- `VideoTrans_Admin.exe` - 管理工具GUI版本
- `VideoTrans_LicenseServer.exe` - 授权服务器
- `server_launcher.exe` - 服务器启动器（后台运行）

### 启动脚本
- `启动VideoTrans.bat` - 一键启动脚本（推荐使用）
- `start_license_server.bat` - 单独启动服务器

### 资源文件
- `videotrans/` - 程序资源目录
- `使用指南.md` - 本文件

## [START] 快速开始

### 方法一：一键启动（推荐）
1. 双击 `启动VideoTrans.bat`
2. 脚本会自动检查并启动授权服务器
3. 然后启动增强版主程序
4. 等待程序完全加载后开始使用

### 方法二：手动启动
1. 先启动授权服务器：
   - 双击 `server_launcher.exe`（推荐，后台运行）
   - 或双击 `start_license_server.bat`
2. 启动主程序：
   - 双击 `VideoTrans_Enhanced.exe`
3. 如需管理功能：
   - 双击 `VideoTrans_Admin.exe`

## ✨ 新功能特性

### [AIM] 用户体验改进
- **启动加载动画**：程序启动时显示加载进度和状态
- **服务器状态指示器**：实时显示授权服务器连接状态
  - 🟢 绿点：服务器在线
  - 🔴 红点：服务器离线
- **后台服务器运行**：服务器启动后自动隐藏命令行窗口
- **GUI管理工具**：图形化的管理界面，无需命令行操作

### [TOOLS] 管理工具功能
- **系统统计**：实时显示卡密和用户统计信息
- **卡密管理**：查看、搜索、导出卡密信息
- **卡密生成**：图形化生成各种类型的卡密
- **服务器监控**：实时监控服务器运行状态

### [CONFIG] 技术改进
- **无控制台窗口**：主程序运行时不显示命令行窗口
- **自动服务器检测**：程序启动时自动检查服务器状态
- **优化的资源管理**：更好的文件和依赖管理

## 📋 测试卡密

程序内置以下测试卡密，可直接使用：

### 7天卡密
- `TEST7D001` - `TEST7D010`

### 30天卡密
- `TEST30D001` - `TEST30D010`

### 90天卡密
- `TEST90D001` - `TEST90D005`

### 365天卡密
- `TEST365D001` - `TEST365D003`

## [SEARCH] 故障排除

### 服务器无法启动
1. 检查端口5000是否被占用
2. 尝试以管理员身份运行
3. 检查防火墙设置

### 主程序启动失败
1. 确保授权服务器已启动
2. 检查网络连接
3. 尝试重新启动服务器

### 授权验证失败
1. 确认使用正确的卡密
2. 检查服务器状态指示器
3. 尝试重新启动服务器

## 📞 技术支持

如遇到问题，请提供以下信息：
- 操作系统版本
- 错误信息截图
- 服务器状态（在线/离线）
- 使用的卡密类型

---

**VideoTrans 增强版** - 更好的用户体验，更强大的功能
"""
    
    with open("build_output/使用指南.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print("[OK] 使用指南已创建")

def main():
    """主构建函数"""
    print("[START] VideoTrans 增强版构建开始")
    print("=" * 60)
    
    total_steps = 8
    
    # 步骤1：清理和准备
    print_step(1, total_steps, "清理构建目录")
    if os.path.exists("build_output"):
        shutil.rmtree("build_output")
    os.makedirs("build_output", exist_ok=True)
    
    # 步骤2：构建增强版主程序
    print_step(2, total_steps, "构建增强版主程序")
    main_data = [
        "videotrans;videotrans"
    ]
    
    if not build_executable("enhanced_main_with_server_status.py", "VideoTrans_Enhanced", main_data):
        print("[ERROR] 主程序构建失败，停止构建")
        return False
    
    # 步骤3：构建GUI管理工具
    print_step(3, total_steps, "构建GUI管理工具")
    if not build_executable("admin_tools_gui.py", "VideoTrans_Admin"):
        print("[ERROR] 管理工具构建失败，停止构建")
        return False
    
    # 步骤4：构建授权服务器
    print_step(4, total_steps, "构建授权服务器")
    server_data = [
        "deployment/server;deployment/server"
    ]
    
    if not build_executable("deployment/server/app_local.py", "VideoTrans_LicenseServer", server_data):
        print("[ERROR] 授权服务器构建失败，停止构建")
        return False
    
    # 步骤5：构建服务器启动器
    print_step(5, total_steps, "构建服务器启动器")
    if not build_executable("server_launcher.py", "server_launcher"):
        print("[ERROR] 服务器启动器构建失败，停止构建")
        return False
    
    # 步骤6：复制资源文件
    print_step(6, total_steps, "复制资源文件")
    
    # 复制videotrans目录
    if os.path.exists("videotrans"):
        copy_directory_contents("videotrans", "build_output/videotrans")
    
    # 复制其他必要文件
    files_to_copy = [
        ("start_license_server.bat", "build_output/start_license_server.bat")
    ]
    
    for src, dst in files_to_copy:
        if os.path.exists(src):
            try:
                shutil.copy2(src, dst)
                print(f"[OK] 复制文件: {src}")
            except Exception as e:
                print(f"[WARN] 复制文件失败: {src}, 错误: {e}")
    
    # 步骤7：创建启动脚本和文档
    print_step(7, total_steps, "创建启动脚本和文档")
    create_enhanced_startup_script()
    create_readme()
    
    # 步骤8：验证构建结果
    print_step(8, total_steps, "验证构建结果")
    
    required_files = [
        "VideoTrans_Enhanced.exe",
        "VideoTrans_Admin.exe", 
        "VideoTrans_LicenseServer.exe",
        "server_launcher.exe",
        "启动VideoTrans.bat",
        "使用指南.md"
    ]
    
    all_files_exist = True
    for file_name in required_files:
        file_path = f"build_output/{file_name}"
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"[OK] {file_name} ({file_size:,} 字节)")
        else:
            print(f"[ERROR] 缺少文件: {file_name}")
            all_files_exist = False
    
    # 构建完成
    print("\n" + "=" * 60)
    if all_files_exist:
        print("[SUCCESS] VideoTrans 增强版构建完成！")
        print("\n📁 构建输出目录: build_output/")
        print("[START] 使用方法: 双击 '启动VideoTrans.bat' 开始使用")
        print("\n✨ 新功能:")
        print("   • 启动加载动画")
        print("   • 服务器状态指示器")
        print("   • GUI管理工具")
        print("   • 后台服务器运行")
        print("   • 一键启动脚本")
        return True
    else:
        print("[ERROR] 构建未完全成功，请检查错误信息")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎊 构建成功完成！")
        else:
            print("\n💥 构建失败！")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n[WARN] 构建被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 构建过程中发生异常: {e}")
        sys.exit(1)