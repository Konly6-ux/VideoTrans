#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 更新系统构建脚本
只构建更新系统相关组件，不依赖复杂的GUI构建
"""

import os
import sys
import shutil
from pathlib import Path
import json
from datetime import datetime

# 项目配置
PROJECT_ROOT = Path(__file__).parent
BUILD_OUTPUT = PROJECT_ROOT / 'build_output_update_system'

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

def copy_core_files():
    """复制核心文件"""
    print("📁 复制核心文件...")
    
    # 复制更新系统文件
    update_files = [
        'enhanced_update_manager.py',
        'update_server.py',
        'update_admin_tool.py',
        'main_with_force_update.py'
    ]
    
    for filename in update_files:
        src_file = PROJECT_ROOT / filename
        if src_file.exists():
            dst_file = BUILD_OUTPUT / filename
            try:
                shutil.copy2(src_file, dst_file)
                print(f"  [OK] 复制 {filename}")
            except Exception as e:
                print(f"  [ERROR] 复制 {filename} 失败: {e}")
        else:
            print(f"  [WARN] 文件不存在: {filename}")
    
    # 复制许可证管理器
    license_dir = PROJECT_ROOT / 'videotrans' / 'license'
    if license_dir.exists():
        dst_license_dir = BUILD_OUTPUT / 'videotrans' / 'license'
        try:
            shutil.copytree(license_dir, dst_license_dir)
            print(f"  [OK] 复制 videotrans/license/")
        except Exception as e:
            print(f"  [ERROR] 复制 videotrans/license/ 失败: {e}")
    
    # 复制部署文件
    deployment_dir = PROJECT_ROOT / 'deployment'
    if deployment_dir.exists():
        dst_deployment_dir = BUILD_OUTPUT / 'deployment'
        try:
            shutil.copytree(deployment_dir, dst_deployment_dir)
            print(f"  [OK] 复制 deployment/")
        except Exception as e:
            print(f"  [ERROR] 复制 deployment/ 失败: {e}")
    
    print("[OK] 核心文件复制完成")
    return True

def create_update_server_structure():
    """创建更新服务器目录结构"""
    print("[WEB] 创建更新服务器结构...")
    
    # 创建更新服务器目录
    update_server_dir = BUILD_OUTPUT / 'update_server'
    update_server_dir.mkdir(exist_ok=True)
    
    # 复制更新服务器文件
    server_files = [
        ('update_server.py', 'update_server.py'),
        ('update_admin_tool.py', 'update_admin_tool.py')
    ]
    
    for src_name, dst_name in server_files:
        src_file = BUILD_OUTPUT / src_name
        if src_file.exists():
            dst_file = update_server_dir / dst_name
            try:
                shutil.copy2(src_file, dst_file)
                print(f"  [OK] 复制 {dst_name}")
            except Exception as e:
                print(f"  [ERROR] 复制 {dst_name} 失败: {e}")
    
    # 创建更新服务器启动脚本
    server_start_script = update_server_dir / 'start_update_server.bat'
    with open(server_start_script, 'w', encoding='utf-8') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 更新服务器

echo ========================================
echo    VideoTrans 更新服务器
echo ========================================
echo.
echo 服务器地址: http://localhost:8080
echo 管理员令牌: 42068654891
echo.
echo 正在启动更新服务器...
python update_server.py

if errorlevel 1 (
    echo.
    echo 更新服务器启动失败
    echo 请检查Python环境和依赖包
    pause
) else (
    echo.
    echo 更新服务器已停止
    pause
)
''')
    
    # 创建管理工具启动脚本
    admin_start_script = update_server_dir / 'start_admin_tool.bat'
    with open(admin_start_script, 'w', encoding='utf-8') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 更新管理工具

echo ========================================
echo    VideoTrans 更新管理工具
echo ========================================
echo.
echo 管理工具启动中...
echo 连接服务器: https://myklbwnb.icu:8080
echo.
python update_admin_tool.py

if errorlevel 1 (
    echo.
    echo 管理工具启动失败
    echo 请检查Python环境和依赖包
    pause
)
''')
    
    # 创建版本配置文件
    version_config = {
        'current_version': '1.0',
        'latest_version': '1.1',
        'download_url': '',
        'update_description': '新版本更新内容：\n- 集成自动更新系统\n- 实现强制更新逻辑\n- 支持实时下载进度\n- 修复已知问题\n- 优化用户体验',
        'is_force_update': True,  # 默认启用强制更新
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
    
    # 创建requirements.txt
    requirements_file = update_server_dir / 'requirements.txt'
    with open(requirements_file, 'w', encoding='utf-8') as f:
        f.write('''
# VideoTrans 更新服务器依赖包
Flask>=2.0.0
requests>=2.25.0
PySide6>=6.0.0
Werkzeug>=2.0.0
''')
    
    print("[OK] 更新服务器结构创建完成")
    return True

def create_client_integration():
    """创建客户端集成文件"""
    print("[MOBILE] 创建客户端集成文件...")
    
    # 创建客户端目录
    client_dir = BUILD_OUTPUT / 'client_integration'
    client_dir.mkdir(exist_ok=True)
    
    # 复制客户端文件
    client_files = [
        ('enhanced_update_manager.py', 'enhanced_update_manager.py'),
        ('main_with_force_update.py', 'main_with_force_update.py')
    ]
    
    for src_name, dst_name in client_files:
        src_file = BUILD_OUTPUT / src_name
        if src_file.exists():
            dst_file = client_dir / dst_name
            try:
                shutil.copy2(src_file, dst_file)
                print(f"  [OK] 复制 {dst_name}")
            except Exception as e:
                print(f"  [ERROR] 复制 {dst_name} 失败: {e}")
    
    # 复制许可证管理器
    if (BUILD_OUTPUT / 'videotrans').exists():
        dst_videotrans = client_dir / 'videotrans'
        try:
            shutil.copytree(BUILD_OUTPUT / 'videotrans', dst_videotrans)
            print(f"  [OK] 复制 videotrans/")
        except Exception as e:
            print(f"  [ERROR] 复制 videotrans/ 失败: {e}")
    
    print("[OK] 客户端集成文件创建完成")
    return True

def create_documentation():
    """创建文档"""
    print("📚 创建使用文档...")
    
    # 主要README
    readme_content = f'''
# VideoTrans 自动更新系统

## 📋 系统概述

本更新系统解决了用户反映的更新问题：
- [OK] 实时下载进度显示
- [OK] 自动安装更新包
- [OK] 强制更新逻辑（旧版本无法使用）
- [OK] 用户友好的更新体验
- [OK] 完整的版本管理

## [BUILD] 系统架构

```
客户端程序 ←→ 更新服务器 ←→ 管理工具
     ↓              ↓           ↓
版本检查        版本管理     上传更新包
强制更新        文件托管     配置管理
自动下载        API服务      监控统计
```

## [PACKAGE] 包含组件

### 服务器端 (`update_server/`)
- `update_server.py` - 更新服务器主程序
- `update_admin_tool.py` - 更新管理工具（GUI）
- `start_update_server.bat` - 启动更新服务器
- `start_admin_tool.bat` - 启动管理工具
- `version_config.json` - 版本配置文件
- `updates/` - 更新包存储目录

### 客户端集成 (`client_integration/`)
- `enhanced_update_manager.py` - 增强的更新管理器
- `main_with_force_update.py` - 带强制更新的主程序
- `videotrans/license/` - 许可证管理模块

## [START] 部署指南

### 1. 服务器部署

#### 在阿里云服务器上部署更新服务器：

```bash
# 1. 上传 update_server/ 目录到服务器
scp -r update_server/ root@47.120.59.48:/opt/videotrans/

# 2. 登录服务器
ssh root@47.120.59.48

# 3. 安装依赖
cd /opt/videotrans/update_server/
pip install -r requirements.txt

# 4. 启动更新服务器
python update_server.py
```

#### 配置域名访问：

1. 确保域名 `myklbwnb.icu` 解析到服务器IP `47.120.59.48`
2. 配置防火墙开放端口 8080
3. 可选：配置Nginx反向代理和SSL证书

### 2. 客户端集成

#### 将更新系统集成到现有程序：

1. **复制文件**
   ```
   复制 client_integration/ 中的文件到你的项目
   ```

2. **修改主程序入口**
   ```python
   # 使用 main_with_force_update.py 作为新的程序入口
   # 或者在现有主程序中集成更新检查逻辑
   ```

3. **配置服务器地址**
   ```python
   # 在 license_manager.py 中确认服务器地址
   self.update_server_url = "https://myklbwnb.icu:8080"
   ```

## [REFRESH] 更新流程

### 用户体验流程

1. **程序启动**
   - 显示启动画面
   - 自动检查更新
   - 验证许可证

2. **发现更新**
   - 显示更新对话框
   - 展示版本信息和更新说明
   - 提供立即更新或稍后提醒选项

3. **强制更新**
   - 检测到强制更新时阻止程序运行
   - 显示强制更新对话框
   - 必须完成更新才能继续使用

4. **下载安装**
   - 实时显示下载进度
   - 自动验证文件完整性
   - 引导用户安装新版本
   - 自动关闭旧版本程序

### 管理员操作流程

1. **上传新版本**
   ```
   运行: start_admin_tool.bat
   → 选择更新包文件
   → 输入版本号和更新说明
   → 设置是否强制更新
   → 开始上传
   ```

2. **配置版本信息**
   ```
   在管理工具中:
   → 修改版本号
   → 编辑更新说明
   → 设置强制更新策略
   → 保存配置
   ```

3. **监控更新状态**
   ```
   查看:
   → 当前版本配置
   → 已上传的文件列表
   → 用户下载统计
   ```

## ⚙️ 配置说明

### 服务器配置

```json
{{
  "current_version": "1.0",
  "latest_version": "1.1", 
  "download_url": "",
  "update_description": "更新说明",
  "is_force_update": true,
  "file_hash": "文件哈希值",
  "file_size": "文件大小",
  "release_date": "发布时间"
}}
```

### 客户端配置

```python
# license_manager.py
self.server_url = "https://myklbwnb.icu"  # 许可证服务器
self.update_server_url = "https://myklbwnb.icu:8080"  # 更新服务器
self.software_version = "1.0"  # 当前版本
```

## 🛡️ 安全特性

- [OK] **文件完整性验证** - MD5哈希校验
- [OK] **管理员权限控制** - 令牌验证
- [OK] **HTTPS传输** - 加密通信
- [OK] **版本签名验证** - 防止恶意更新
- [OK] **下载限速保护** - 防止服务器过载

## [CONFIG] 故障排除

### 常见问题

1. **更新检查失败**
   ```
   检查项目:
   - 网络连接是否正常
   - 服务器是否运行
   - 域名解析是否正确
   - 防火墙端口是否开放
   ```

2. **下载失败**
   ```
   可能原因:
   - 网络不稳定
   - 服务器存储空间不足
   - 文件权限问题
   - 临时目录空间不足
   ```

3. **强制更新无法绕过**
   ```
   这是设计行为:
   - 强制更新确保安全性
   - 旧版本存在安全隐患
   - 必须更新才能继续使用
   ```

### 日志文件

- 更新服务器: `update_server.log`
- 客户端更新: 程序运行目录中的日志
- 管理工具: GUI界面显示状态

## [STATS] API接口

### 更新检查
```
GET /api/v1/update/check?version=1.0
返回: 版本比较结果和更新信息
```

### 文件下载
```
GET /api/v1/update/download/<version>
返回: 对应版本的安装包文件
```

### 管理接口（需要管理员权限）
```
POST /api/v1/update/upload - 上传更新包
GET/POST /api/v1/update/config - 管理版本配置
GET /api/v1/update/files - 列出文件
DELETE /api/v1/update/delete/<filename> - 删除文件
```

## 📞 技术支持

### 联系方式
- 服务器IP: 47.120.59.48
- 域名: myklbwnb.icu
- 管理员令牌: 42068654891

### 部署支持
如需部署协助，请提供：
1. 服务器访问权限
2. 域名管理权限
3. 现有程序源码
4. 具体集成需求

---

**构建时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**系统版本**: 1.1 (完整自动更新系统)
**解决问题**: 用户反映的所有更新问题
'''
    
    readme_file = BUILD_OUTPUT / 'README.md'
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    # 创建部署指南
    deploy_guide = BUILD_OUTPUT / '部署指南.md'
    with open(deploy_guide, 'w', encoding='utf-8') as f:
        f.write(f'''
# VideoTrans 自动更新系统 - 部署指南

## [AIM] 解决的问题

根据用户反馈，本更新系统解决了以下问题：

1. [ERROR] **原问题**: 点击下载按钮跳转到无用HTML界面
   [OK] **解决**: 实现真实文件下载，显示下载进度

2. [ERROR] **原问题**: 没有本地更新安装包
   [OK] **解决**: 自动下载到本地临时目录，引导安装

3. [ERROR] **原问题**: 旧版本仍可使用（逻辑错误）
   [OK] **解决**: 强制更新逻辑，旧版本完全无法使用

4. [ERROR] **原问题**: 更新过程不透明
   [OK] **解决**: 完整的更新流程提示和进度显示

## [START] 快速部署

### 第一步：服务器部署

```bash
# 1. 连接到你的阿里云服务器
ssh root@47.120.59.48

# 2. 创建项目目录
mkdir -p /opt/videotrans
cd /opt/videotrans

# 3. 上传 update_server 目录
# (使用FTP、SCP或其他方式上传)

# 4. 安装Python依赖
cd update_server
pip install Flask requests PySide6 Werkzeug

# 5. 启动更新服务器
python update_server.py
```

### 第二步：域名配置

1. **DNS解析**
   - 确保 `myklbwnb.icu` 解析到 `47.120.59.48`
   - 添加A记录指向服务器IP

2. **防火墙配置**
   ```bash
   # 开放端口8080
   firewall-cmd --permanent --add-port=8080/tcp
   firewall-cmd --reload
   ```

3. **SSL证书（可选）**
   - 申请免费SSL证书
   - 配置HTTPS访问

### 第三步：客户端集成

1. **替换主程序入口**
   ```python
   # 使用 main_with_force_update.py 替换原有的主程序入口
   # 或者集成更新检查逻辑到现有程序
   ```

2. **配置服务器地址**
   ```python
   # 在 license_manager.py 中确认配置
   self.update_server_url = "https://myklbwnb.icu:8080"
   ```

3. **测试更新流程**
   - 启动程序测试更新检查
   - 验证强制更新逻辑
   - 确认下载和安装流程

## 📋 使用流程

### 管理员发布新版本

1. **准备更新包**
   - 构建新版本的安装包（.exe文件）
   - 准备更新说明文档

2. **上传更新包**
   ```bash
   # 运行管理工具
   cd update_server
   python update_admin_tool.py
   ```
   - 选择更新包文件
   - 输入版本号（如1.1）
   - 编写更新说明
   - 设置是否强制更新
   - 点击上传

3. **配置更新策略**
   - 设置强制更新：`is_force_update = true`
   - 编辑更新说明
   - 保存配置

### 用户更新体验

1. **启动程序**
   - 程序自动检查更新
   - 显示启动画面和检查进度

2. **发现更新（强制更新）**
   - 显示强制更新对话框
   - 用户无法关闭或跳过
   - 必须点击"立即更新"

3. **下载过程**
   - 实时显示下载进度
   - 显示下载速度和剩余时间
   - 自动验证文件完整性

4. **安装更新**
   - 下载完成后提示安装
   - 自动启动安装程序
   - 关闭当前程序

## [CONFIG] 配置文件说明

### version_config.json
```json
{{
  "current_version": "1.0",          // 当前基准版本
  "latest_version": "1.1",           // 最新版本
  "download_url": "",                 // 外部下载链接（可选）
  "update_description": "更新说明",   // 更新内容描述
  "is_force_update": true,            // 是否强制更新
  "file_hash": "md5哈希值",           // 文件完整性校验
  "file_size": "文件大小",            // 文件大小（字节）
  "release_date": "发布时间"          // ISO格式时间戳
}}
```

### 强制更新逻辑
```python
# 当 is_force_update = true 时：
# 1. 检测到新版本立即阻止程序运行
# 2. 显示强制更新对话框，无法关闭
# 3. 用户必须完成更新才能继续使用
# 4. 旧版本完全无法绕过更新检查
```

## [TOOLS] 故障排除

### 服务器问题

1. **服务器无法启动**
   ```bash
   # 检查端口占用
   netstat -tlnp | grep 8080
   
   # 检查Python环境
   python --version
   pip list | grep Flask
   ```

2. **无法访问服务器**
   ```bash
   # 检查防火墙
   firewall-cmd --list-ports
   
   # 检查服务状态
   curl http://localhost:8080/api/v1/health
   ```

### 客户端问题

1. **更新检查失败**
   - 检查网络连接
   - 验证服务器地址配置
   - 查看错误日志

2. **下载失败**
   - 检查临时目录权限
   - 验证文件大小和网络稳定性
   - 重试下载

3. **强制更新无法绕过**
   - 这是正常行为
   - 确保安全性和版本一致性
   - 联系管理员获取最新版本

## [STATS] 监控和统计

### 服务器日志
```bash
# 查看更新服务器日志
tail -f update_server.log

# 查看访问统计
grep "更新检查请求" update_server.log | wc -l
grep "下载请求" update_server.log | wc -l
```

### 用户统计
- 更新检查次数
- 下载完成率
- 版本分布情况
- 错误率统计

---

**部署完成后，用户将获得完全透明、用户友好的自动更新体验！**
''')
    
    print("[OK] 使用文档创建完成")
    return True

def create_test_scripts():
    """创建测试脚本"""
    print("🧪 创建测试脚本...")
    
    # 创建测试目录
    test_dir = BUILD_OUTPUT / 'tests'
    test_dir.mkdir(exist_ok=True)
    
    # 创建更新检查测试脚本
    test_update_script = test_dir / 'test_update_check.py'
    with open(test_update_script, 'w', encoding='utf-8') as f:
        f.write('''
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新检查功能
"""

import requests
import json

def test_update_check():
    """测试更新检查API"""
    server_url = "https://myklbwnb.icu:8080"
    
    print("[REFRESH] 测试更新检查...")
    
    try:
        response = requests.get(
            f"{server_url}/api/v1/update/check",
            params={'version': '1.0'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("[OK] 更新检查成功")
            print(f"📋 响应内容: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get('has_update'):
                print(f"🆕 发现新版本: {result.get('latest_version')}")
                print(f"[LOCK] 强制更新: {'是' if result.get('is_force_update') else '否'}")
            else:
                print("[OK] 当前已是最新版本")
        else:
            print(f"[ERROR] 更新检查失败: HTTP {response.status_code}")
            print(f"错误内容: {response.text}")
            
    except Exception as e:
        print(f"[ERROR] 更新检查异常: {e}")

def test_health_check():
    """测试健康检查"""
    server_url = "https://myklbwnb.icu:8080"
    
    print("🏥 测试健康检查...")
    
    try:
        response = requests.get(
            f"{server_url}/api/v1/health",
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print("[OK] 服务器健康")
            print(f"📋 状态: {result.get('status')}")
            print(f"💬 消息: {result.get('message')}")
        else:
            print(f"[ERROR] 健康检查失败: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"[ERROR] 健康检查异常: {e}")

if __name__ == "__main__":
    print("🧪 VideoTrans 更新系统测试")
    print("=" * 40)
    
    test_health_check()
    print()
    test_update_check()
    
    print("\n[SUCCESS] 测试完成")
''')
    
    # 创建测试批处理文件
    test_bat = test_dir / 'run_tests.bat'
    with open(test_bat, 'w', encoding='utf-8') as f:
        f.write('''
@echo off
chcp 65001 >nul
title VideoTrans 更新系统测试

echo ========================================
echo    VideoTrans 更新系统测试
echo ========================================
echo.

echo 开始测试更新系统...
echo.

python test_update_check.py

echo.
echo 按任意键退出...
pause >nul
''')
    
    print("[OK] 测试脚本创建完成")
    return True

def main():
    """主构建流程"""
    print("[BUILD] VideoTrans 更新系统构建开始")
    print(f"📁 构建目录: {BUILD_OUTPUT}")
    print("="*50)
    
    # 1. 清理构建目录
    if not clean_build_directory():
        return 1
    
    # 2. 复制核心文件
    if not copy_core_files():
        return 1
    
    # 3. 创建更新服务器结构
    if not create_update_server_structure():
        return 1
    
    # 4. 创建客户端集成
    if not create_client_integration():
        return 1
    
    # 5. 创建文档
    if not create_documentation():
        return 1
    
    # 6. 创建测试脚本
    if not create_test_scripts():
        return 1
    
    print("="*50)
    print("[SUCCESS] 更新系统构建完成！")
    print(f"[PACKAGE] 输出目录: {BUILD_OUTPUT.absolute()}")
    print("\n📋 构建内容:")
    print("  [OK] update_server/ - 更新服务器组件")
    print("  [OK] client_integration/ - 客户端集成文件")
    print("  [OK] tests/ - 测试脚本")
    print("  [OK] README.md - 完整使用文档")
    print("  [OK] 部署指南.md - 详细部署说明")
    print("\n[START] 下一步操作:")
    print("  1. 将 update_server/ 部署到阿里云服务器")
    print("  2. 配置域名 myklbwnb.icu 解析")
    print("  3. 将 client_integration/ 集成到现有程序")
    print("  4. 使用 tests/ 中的脚本测试功能")
    print("\n📚 详细说明请查看生成的文档")
    print("\n[AIM] 解决问题:")
    print("  [OK] 实时下载进度显示")
    print("  [OK] 自动安装更新包")
    print("  [OK] 强制更新逻辑（旧版本无法使用）")
    print("  [OK] 用户友好的更新体验")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())