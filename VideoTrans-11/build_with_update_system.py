#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 完整构建脚本（包含更新系统）
构建包含自动更新功能的完整部署包
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import json
from datetime import datetime

# 项目配置
PROJECT_ROOT = Path(__file__).parent
BUILD_OUTPUT = PROJECT_ROOT / 'build_output_with_update'
RESOURCE_DIRS = ['videotrans', 'ffmpeg', 'models']

def clean_build_directory():
    """清理构建目录"""
    print("🧹 清理构建目录...")
    if BUILD_OUTPUT.exists():
        try:
            shutil.rmtree(BUILD_OUTPUT)
        except PermissionError as e:
            print(f"[ERROR] 清理失败: {e}")
            print("[TIP] 请关闭相关程序后重试")
            return False
    
    BUILD_OUTPUT.mkdir(exist_ok=True)
    print("[OK] 构建目录清理完成")
    return True

def build_executable(script_name, exe_name, additional_data=None, hidden_imports=None):
    """构建可执行文件"""
    print(f"🔨 构建 {exe_name}...")
    
    cmd = [
        'python', '-m', 'PyInstaller',
        '--onefile',
        '--noconsole',
        f'--name={exe_name}',
        f'--distpath={BUILD_OUTPUT}',
        '--clean'
    ]
    
    # 添加数据文件
    if additional_data:
        for data in additional_data:
            cmd.extend(['--add-data', data])
    
    # 添加隐藏导入
    if hidden_imports:
        for imp in hidden_imports:
            cmd.extend(['--hidden-import', imp])
    
    # 添加脚本文件
    cmd.append(script_name)
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"[OK] {exe_name} 构建成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] {exe_name} 构建失败:")
        print(f"错误输出: {e.stderr}")
        return False

def copy_resources():
    """复制资源文件"""
    print("📁 复制资源文件...")
    
    copied_count = 0
    
    # 复制资源目录
    for resource_dir in RESOURCE_DIRS:
        src_path = PROJECT_ROOT / resource_dir
        if src_path.exists():
            dst_path = BUILD_OUTPUT / resource_dir
            try:
                shutil.copytree(src_path, dst_path)
                print(f"  [OK] 复制 {resource_dir}/")
                copied_count += 1
            except Exception as e:
                print(f"  [ERROR] 复制 {resource_dir}/ 失败: {e}")
        else:
            print(f"  [WARN] 跳过不存在的目录: {resource_dir}/")
    
    # 复制重要文件
    important_files = [
        'requirements.txt',
        'README.md',
        'LICENSE',
        'config.json'
    ]
    
    for filename in important_files:
        src_file = PROJECT_ROOT / filename
        if src_file.exists():
            dst_file = BUILD_OUTPUT / filename
            try:
                shutil.copy2(src_file, dst_file)
                print(f"  [OK] 复制 {filename}")
                copied_count += 1
            except Exception as e:
                print(f"  [ERROR] 复制 {filename} 失败: {e}")
    
    print(f"[OK] 资源文件复制完成 (共 {copied_count} 项)")
    return True

def create_update_server_files():
    """创建更新服务器相关文件"""
    print("[WEB] 创建更新服务器文件...")
    
    # 创建更新服务器目录
    update_server_dir = BUILD_OUTPUT / 'update_server'
    update_server_dir.mkdir(exist_ok=True)
    
    # 复制更新服务器文件
    server_files = [
        'update_server.py',
        'update_admin_tool.py'
    ]
    
    for filename in server_files:
        src_file = PROJECT_ROOT / filename
        if src_file.exists():
            dst_file = update_server_dir / filename
            try:
                shutil.copy2(src_file, dst_file)
                print(f"  [OK] 复制 {filename}")
            except Exception as e:
                print(f"  [ERROR] 复制 {filename} 失败: {e}")
    
    # 创建更新服务器启动脚本
    server_start_script = update_server_dir / 'start_update_server.bat'
    with open(server_start_script, 'w', encoding='gbk') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 更新服务器

echo ========================================
echo    VideoTrans 更新服务器
echo ========================================
echo.

echo 正在启动更新服务器...
python update_server.py

if errorlevel 1 (
    echo.
    echo [ERROR] 更新服务器启动失败
    echo 请检查Python环境和依赖包
    pause
) else (
    echo.
    echo [OK] 更新服务器已停止
    pause
)
''')
    
    # 创建管理工具启动脚本
    admin_start_script = update_server_dir / 'start_admin_tool.bat'
    with open(admin_start_script, 'w', encoding='gbk') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 更新管理工具

echo ========================================
echo    VideoTrans 更新管理工具
echo ========================================
echo.

echo 正在启动管理工具...
python update_admin_tool.py

if errorlevel 1 (
    echo.
    echo [ERROR] 管理工具启动失败
    echo 请检查Python环境和依赖包
    pause
)
''')
    
    # 创建版本配置文件
    version_config = {
        'current_version': '1.0',
        'latest_version': '1.1',
        'download_url': '',
        'update_description': '新版本更新内容：\n- 集成自动更新系统\n- 修复已知问题\n- 优化用户体验\n- 新增强制更新功能',
        'is_force_update': False,
        'file_hash': '',
        'file_size': 0,
        'release_date': datetime.now().isoformat()
    }
    
    config_file = update_server_dir / 'version_config.json'
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(version_config, f, ensure_ascii=False, indent=2)
    
    # 创建更新包目录
    updates_dir = update_server_dir / 'updates'
    updates_dir.mkdir(exist_ok=True)
    
    print("[OK] 更新服务器文件创建完成")
    return True

def create_startup_scripts():
    """创建启动脚本"""
    print("[NOTE] 创建启动脚本...")
    
    # 主程序启动脚本
    main_script = BUILD_OUTPUT / '启动VideoTrans.bat'
    with open(main_script, 'w', encoding='gbk') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans Mimi定制版

echo ========================================
echo    VideoTrans Mimi定制版
echo ========================================
echo.
echo [START] 正在启动程序...
echo 📋 检查更新和许可证...
echo.

:: 启动主程序（带更新检查）
start "" "VideoTrans_Enhanced.exe"

:: 等待程序启动
timeout /t 2 /nobreak >nul

echo [OK] 程序启动完成
exit
''')
    
    # 管理工具启动脚本
    admin_script = BUILD_OUTPUT / '启动管理工具.bat'
    with open(admin_script, 'w', encoding='gbk') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 管理工具

echo ========================================
echo    VideoTrans 管理工具
echo ========================================
echo.
echo [CONFIG] 正在启动管理工具...
echo.

:: 启动管理工具
start "" "VideoTrans_Admin.exe"

:: 等待程序启动
timeout /t 2 /nobreak >nul

echo [OK] 管理工具启动完成
exit
''')
    
    # 许可证服务器启动脚本
    license_script = BUILD_OUTPUT / '启动许可证服务器.bat'
    with open(license_script, 'w', encoding='gbk') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 许可证服务器

echo ========================================
echo    VideoTrans 许可证服务器
echo ========================================
echo.
echo [SECURE] 正在启动许可证服务器...
echo.

:: 启动许可证服务器
start "" "VideoTrans_LicenseServer.exe"

:: 等待服务器启动
timeout /t 3 /nobreak >nul

echo [OK] 许可证服务器启动完成
echo [WEB] 服务地址: http://localhost:5000
echo [STATS] 管理界面: http://localhost:5000/admin
echo.
echo 按任意键关闭此窗口...
pause >nul
''')
    
    print("[OK] 启动脚本创建完成")
    return True

def create_documentation():
    """创建文档"""
    print("📚 创建使用文档...")
    
    readme_content = f'''
# VideoTrans Mimi定制版 - 完整部署包（含自动更新系统）

## 📋 包含内容

### 主要程序
- `VideoTrans_Enhanced.exe` - 主程序（带自动更新检查）
- `VideoTrans_Admin.exe` - 后台管理工具（GUI界面）
- `VideoTrans_LicenseServer.exe` - 许可证服务器

### 更新系统
- `update_server/` - 更新服务器组件
  - `update_server.py` - 更新服务器主程序
  - `update_admin_tool.py` - 更新管理工具
  - `start_update_server.bat` - 启动更新服务器
  - `start_admin_tool.bat` - 启动更新管理工具
  - `version_config.json` - 版本配置文件
  - `updates/` - 更新包存储目录

### 启动脚本
- `启动VideoTrans.bat` - 一键启动主程序
- `启动管理工具.bat` - 一键启动管理工具
- `启动许可证服务器.bat` - 一键启动许可证服务器

### 资源文件
- `videotrans/` - 程序资源目录
- `ffmpeg/` - FFmpeg工具（如果存在）
- `models/` - AI模型文件（如果存在）

## [START] 快速开始

### 1. 首次部署

1. **启动许可证服务器**
   ```
   双击运行: 启动许可证服务器.bat
   ```
   - 服务器将在 http://localhost:5000 启动
   - 管理界面: http://localhost:5000/admin

2. **启动主程序**
   ```
   双击运行: 启动VideoTrans.bat
   ```
   - 程序会自动检查更新和许可证
   - 首次运行需要输入许可证密钥

### 2. 管理操作

1. **后台管理**
   ```
   双击运行: 启动管理工具.bat
   ```
   - 生成许可证密钥
   - 查看用户统计
   - 管理许可证状态

2. **更新管理**
   ```
   cd update_server
   双击运行: start_admin_tool.bat
   ```
   - 上传新版本安装包
   - 配置版本信息
   - 设置强制更新策略

## [REFRESH] 自动更新系统

### 更新流程

1. **版本检查**
   - 程序启动时自动检查更新
   - 连接更新服务器获取最新版本信息

2. **可选更新**
   - 用户可选择立即更新或稍后提醒
   - 点击更新后自动下载安装包
   - 下载完成后提示用户安装

3. **强制更新**
   - 检测到强制更新时阻止程序继续运行
   - 必须完成更新才能使用软件
   - 自动下载并引导用户安装

### 更新服务器部署

1. **启动更新服务器**
   ```bash
   cd update_server
   python update_server.py
   ```
   - 服务器运行在端口 8080
   - 提供更新检查和文件下载服务

2. **配置域名访问**
   - 修改 `license_manager.py` 中的服务器地址
   - 当前配置: `https://myklbwnb.icu:8080`
   - 确保域名解析到服务器IP

3. **上传更新包**
   ```bash
   cd update_server
   python update_admin_tool.py
   ```
   - 使用管理工具上传新版本
   - 配置版本信息和更新说明
   - 设置强制更新策略

## [SECURE] 许可证系统

### 测试许可证
- `Kun-TEST-0001-DEMO` (7天)
- `Kun-TEST-0002-DEMO` (30天)
- `Kun-TEST-0003-DEMO` (90天)
- `Kun-TEST-0004-DEMO` (365天)
- `Kun-ADMIN-MASTER-42068654891` (365天管理员)

### 许可证管理
1. 使用管理工具生成新的许可证
2. 支持不同时长: 7天、30天、90天、365天
3. 硬件绑定防止多设备使用
4. 离线验证支持网络异常情况

## ⚙️ 配置说明

### 服务器配置
- **许可证服务器**: http://localhost:5000
- **更新服务器**: https://myklbwnb.icu:8080
- **管理员令牌**: 42068654891

### 版本配置
- 当前版本: 1.0
- 软件名称: VideoTrans Mimi定制版
- 许可证前缀: Kun

## [TOOLS] 故障排除

### 常见问题

1. **程序无法启动**
   - 检查许可证服务器是否运行
   - 确认许可证密钥有效
   - 查看错误日志

2. **更新检查失败**
   - 检查网络连接
   - 确认更新服务器运行状态
   - 验证域名解析

3. **许可证验证失败**
   - 检查许可证密钥格式
   - 确认硬件环境未改变
   - 重新输入许可证密钥

### 日志文件
- 许可证服务器: `license_server.log`
- 更新服务器: `update_server.log`
- 主程序: 查看程序运行目录

## 📞 技术支持

如有问题，请联系技术支持：
- 邮箱: support@example.com
- 电话: 400-xxx-xxxx
- 在线客服: https://example.com/support

---

**构建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**版本**: 1.1 (含自动更新系统)
**构建环境**: Windows
'''
    
    readme_file = BUILD_OUTPUT / 'README.md'
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("[OK] 使用文档创建完成")
    return True

def main():
    """主构建流程"""
    print("[BUILD] VideoTrans 完整构建开始（含自动更新系统）")
    print(f"📁 构建目录: {BUILD_OUTPUT}")
    print("="*50)
    
    # 1. 清理构建目录
    if not clean_build_directory():
        return 1
    
    # 2. 构建主程序（带更新检查）
    main_data = [
        'videotrans;videotrans',
        'deployment;deployment'
    ]
    main_hidden_imports = [
        'PySide6.QtCore',
        'PySide6.QtWidgets', 
        'PySide6.QtGui',
        'requests',
        'cryptography'
    ]
    
    if not build_executable(
        'main_with_force_update.py',
        'VideoTrans_Enhanced',
        main_data,
        main_hidden_imports
    ):
        return 1
    
    # 3. 构建管理工具
    admin_data = [
        'videotrans;videotrans',
        'deployment;deployment'
    ]
    admin_hidden_imports = [
        'PySide6.QtCore',
        'PySide6.QtWidgets',
        'PySide6.QtGui',
        'requests'
    ]
    
    if not build_executable(
        'admin_tools_gui.py',
        'VideoTrans_Admin',
        admin_data,
        admin_hidden_imports
    ):
        return 1
    
    # 4. 构建许可证服务器
    server_data = [
        'deployment;deployment'
    ]
    server_hidden_imports = [
        'flask',
        'sqlalchemy',
        'requests'
    ]
    
    if not build_executable(
        'deployment/server/app_local.py',
        'VideoTrans_LicenseServer',
        server_data,
        server_hidden_imports
    ):
        return 1
    
    # 5. 复制资源文件
    if not copy_resources():
        return 1
    
    # 6. 创建更新服务器文件
    if not create_update_server_files():
        return 1
    
    # 7. 创建启动脚本
    if not create_startup_scripts():
        return 1
    
    # 8. 创建文档
    if not create_documentation():
        return 1
    
    print("="*50)
    print("[SUCCESS] 构建完成！")
    print(f"[PACKAGE] 输出目录: {BUILD_OUTPUT.absolute()}")
    print("\n📋 构建内容:")
    print("  [OK] VideoTrans_Enhanced.exe - 主程序（带自动更新）")
    print("  [OK] VideoTrans_Admin.exe - 管理工具")
    print("  [OK] VideoTrans_LicenseServer.exe - 许可证服务器")
    print("  [OK] update_server/ - 更新服务器组件")
    print("  [OK] 启动脚本和使用文档")
    print("\n[START] 使用说明:")
    print("  1. 双击 '启动许可证服务器.bat' 启动许可证服务")
    print("  2. 双击 '启动VideoTrans.bat' 启动主程序")
    print("  3. 使用 update_server/ 中的工具管理更新")
    print("\n📚 详细说明请查看 README.md")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())