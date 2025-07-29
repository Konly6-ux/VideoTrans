#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
授权服务器独立打包脚本
创建无依赖的授权服务器可执行文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_license_server():
    """构建授权服务器可执行文件"""
    print("=== 授权服务器打包脚本 ===")
    print("正在构建独立的授权服务器...")
    
    # 确保build_output目录存在
    os.makedirs('build_output', exist_ok=True)
    
    # 检查服务器脚本是否存在
    server_script = 'deployment/server/app_local.py'
    if not os.path.exists(server_script):
        print(f"[ERROR] 错误: 未找到服务器脚本 {server_script}")
        return False
    
    print(f"[OK] 找到服务器脚本: {server_script}")
    
    # PyInstaller命令
    cmd = [
        'python', '-m', 'PyInstaller',
        '--onefile',
        '--console',
        '--distpath=build_output',
        '--name=VideoTrans_LicenseServer',
        # 添加必要的数据文件
        '--add-data=deployment/server;deployment/server',
        # 隐藏导入
        '--hidden-import=flask',
        '--hidden-import=flask_sqlalchemy',
        '--hidden-import=sqlalchemy',
        '--hidden-import=sqlite3',
        '--hidden-import=hashlib',
        '--hidden-import=secrets',
        '--hidden-import=datetime',
        '--hidden-import=logging',
        '--hidden-import=pathlib',
        # 排除不必要的模块
        '--exclude-module=tkinter',
        '--exclude-module=matplotlib',
        '--exclude-module=numpy',
        '--exclude-module=pandas',
        server_script
    ]
    
    try:
        print("执行命令:", ' '.join(cmd))
        result = subprocess.run(cmd, check=True, text=True)
        print("[OK] 授权服务器构建成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] 授权服务器构建失败: {e}")
        return False

def create_server_startup_script():
    """创建服务器启动脚本"""
    print("\n创建服务器启动脚本...")
    
    startup_script_content = '''@echo off
chcp 65001 >nul
echo ========================================
echo    VideoTrans 授权服务器启动器
echo ========================================
echo.
echo 正在启动授权服务器...
echo.

cd /d "%~dp0"

REM 检查服务器可执行文件是否存在
if not exist "VideoTrans_LicenseServer.exe" (
    echo [ERROR] 错误: 未找到授权服务器程序
    echo 请确保 VideoTrans_LicenseServer.exe 文件存在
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
echo [TIP] 提示: 关闭此窗口也会停止服务器
echo.
echo ========================================
echo.

REM 启动服务器
"VideoTrans_LicenseServer.exe"

echo.
echo 服务器已停止
pause
'''
    
    script_path = 'build_output/start_license_server.bat'
    try:
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(startup_script_content)
        print(f"[OK] 启动脚本创建成功: {script_path}")
        return True
    except Exception as e:
        print(f"[ERROR] 启动脚本创建失败: {e}")
        return False

def create_readme():
    """创建使用说明文件"""
    print("\n创建使用说明文件...")
    
    readme_content = '''# VideoTrans 授权服务器使用说明

## 📋 文件说明

- `VideoTrans_LicenseServer.exe` - 授权服务器主程序（独立可执行文件）
- `start_license_server.bat` - 服务器启动脚本
- `VideoTrans.exe` - 主程序
- `VideoTrans_Admin.exe` - 管理工具

## [START] 启动步骤

### 方法一：使用启动脚本（推荐）
1. 双击运行 `start_license_server.bat`
2. 等待服务器启动完成
3. 看到 "服务器将在以下地址运行" 提示后，服务器已就绪

### 方法二：直接运行
1. 双击运行 `VideoTrans_LicenseServer.exe`
2. 控制台会显示服务器启动信息

## [CONFIG] 服务器信息

- **服务地址**: http://localhost:5000
- **管理员令牌**: 42068654891
- **数据库文件**: 自动创建在程序目录下

## [TIP] 使用提示

1. **首次启动**: 服务器会自动创建数据库和测试卡密
2. **管理卡密**: 启动服务器后，运行 `VideoTrans_Admin.exe` 进行管理
3. **停止服务器**: 按 Ctrl+C 或关闭控制台窗口
4. **重启服务器**: 关闭后重新运行启动脚本

## [SECURE] 测试卡密

服务器首次启动时会自动创建以下测试卡密：
- `Kun-TEST-0001-DEMO` (7天)
- `Kun-TEST-0002-DEMO` (30天)
- `Kun-TEST-0003-DEMO` (90天)
- `Kun-TEST-0004-DEMO` (365天)
- `Kun-ADMIN-MASTER-42068654891` (365天)

## [WARN] 注意事项

1. 服务器必须保持运行状态，主程序才能正常验证授权
2. 不要删除数据库文件，否则会丢失所有卡密数据
3. 管理员令牌请妥善保管，用于管理工具登录
4. 如需更改端口，请修改服务器程序源码后重新打包

## 🆘 故障排除

### 问题：服务器启动失败
- 检查端口5000是否被其他程序占用
- 确保防火墙允许程序运行
- 以管理员身份运行

### 问题：主程序无法连接服务器
- 确保服务器正在运行
- 检查服务器地址是否为 http://localhost:5000
- 重启服务器和主程序

### 问题：卡密验证失败
- 确保使用正确的卡密格式
- 检查卡密是否已过期
- 使用管理工具查看卡密状态
'''
    
    readme_path = 'build_output/授权服务器使用说明.md'
    try:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"[OK] 使用说明创建成功: {readme_path}")
        return True
    except Exception as e:
        print(f"[ERROR] 使用说明创建失败: {e}")
        return False

def main():
    """主函数"""
    print("=== VideoTrans 授权服务器独立打包工具 ===")
    print("此工具将创建无依赖的授权服务器可执行文件")
    print()
    
    # 构建步骤
    steps = [
        ("构建授权服务器", build_license_server),
        ("创建启动脚本", create_server_startup_script),
        ("创建使用说明", create_readme)
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"\n执行步骤: {step_name}")
        if step_func():
            success_count += 1
            print(f"✓ {step_name} 完成")
        else:
            print(f"✗ {step_name} 失败")
    
    print(f"\n=== 构建完成 ===")
    print(f"成功完成 {success_count}/{len(steps)} 个步骤")
    
    if success_count == len(steps):
        print("\n[SUCCESS] 授权服务器打包成功!")
        print("\n📁 构建输出目录: build_output/")
        print("📋 生成的文件:")
        print("  - VideoTrans_LicenseServer.exe (授权服务器)")
        print("  - start_license_server.bat (启动脚本)")
        print("  - 授权服务器使用说明.md (使用说明)")
        print("\n[TIP] 使用方法:")
        print("  1. 双击运行 build_output/start_license_server.bat")
        print("  2. 等待服务器启动完成")
        print("  3. 运行主程序进行测试")
    else:
        print("\n[WARN] 部分步骤失败，请检查错误信息")

if __name__ == '__main__':
    main()