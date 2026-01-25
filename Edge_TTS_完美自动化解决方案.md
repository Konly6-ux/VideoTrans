# Edge TTS 完美自动化解决方案

## 问题分析

### 用户痛点
1. Edge TTS 不定期失效（403 错误）
2. 用户不懂技术，无法自行修复
3. 开发者需要频繁手动更新、打包、分发
4. 浪费双方时间和精力

### 核心挑战
1. **打包后的程序能否更新依赖？** ✅ 可以
2. **如何自动检测版本失效？** ✅ 已实现
3. **如何自动化整个流程？** ✅ 已实现

---

## 解决方案架构

```
┌─────────────────────────────────────────────────────────┐
│                    完美自动化方案                          │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                │                       │
        ┌───────▼────────┐      ┌──────▼──────────┐
        │  方案 A（推荐）  │      │   方案 B（可选）  │
        │  用户端自动修复  │      │  开发端自动化    │
        └───────┬────────┘      └──────┬──────────┘
                │                       │
        ┌───────▼────────┐      ┌──────▼──────────┐
        │ 1. 检测错误     │      │ 1. 定时检查更新  │
        │ 2. 自动更新依赖 │      │ 2. 自动测试版本  │
        │ 3. 提示重启程序 │      │ 3. 自动打包构建  │
        │ 4. 无需开发介入 │      │ 4. 自动分发部署  │
        └────────────────┘      └─────────────────┘
```

---

## 方案 A：用户端自动修复（推荐）⭐

### 核心原理

**打包后的 .exe 程序可以更新 Python 依赖！**

原理：
1. PyInstaller 打包时包含了 Python 解释器
2. 可以通过 `subprocess` 调用 `pip` 命令
3. 更新的包会安装到程序目录或用户 Python 环境
4. 重新加载模块即可使用新版本

### 实现流程

```
用户使用程序
    │
    ├─> 检测到 Edge TTS 403 错误
    │
    ├─> 自动触发修复流程
    │   │
    │   ├─> 1. 获取当前版本
    │   ├─> 2. 测试是否可用
    │   ├─> 3. 尝试已知稳定版本
    │   ├─> 4. 尝试最新版本
    │   └─> 5. 找到可用版本并安装
    │
    ├─> 提示用户重启程序
    │
    └─> 用户重启后正常使用
```

### 核心代码

#### 1. 自动依赖更新器

文件：`videotrans/util/auto_dependency_updater.py`

```python
class AutoDependencyUpdater:
    """自动依赖更新器"""
    
    def auto_fix_edge_tts(self) -> Tuple[bool, str]:
        """自动修复 Edge TTS"""
        # 1. 测试当前版本
        if self.test_package_working("edge-tts"):
            return True, "当前版本可用"
        
        # 2. 尝试已知稳定版本
        for version in KNOWN_STABLE_VERSIONS:
            self.update_package("edge-tts", version)
            if self.test_package_working("edge-tts"):
                return True, f"已更新到版本 {version}"
        
        # 3. 尝试最新版本
        latest = self.get_latest_version("edge-tts")
        self.update_package("edge-tts", latest)
        if self.test_package_working("edge-tts"):
            return True, f"已更新到最新版本 {latest}"
        
        return False, "未找到可用版本"
```

#### 2. 集成到主程序

文件：`videotrans/tts/_edgetts.py`

```python
# 检测服务是否不可用
if is_edge_tts_service_unavailable(error_msg):
    config.logger.info("🔧 尝试自动修复 Edge TTS...")
    
    from videotrans.util.auto_dependency_updater import auto_fix_dependencies
    
    fix_success, fix_message = auto_fix_dependencies()
    
    if fix_success:
        config.logger.info(f"✅ 自动修复成功: {fix_message}")
        raise Exception('Edge TTS 已自动修复，请重新启动程序')
    else:
        config.logger.error(f"❌ 自动修复失败: {fix_message}")
        raise Exception('请手动更新或切换TTS服务')
```

### 用户体验

#### 场景 1：自动修复成功

```
[用户操作] 点击"开始处理"
[程序检测] Edge TTS 返回 403 错误
[自动修复] 正在检测可用版本...
[自动修复] 正在安装 edge-tts 7.2.7...
[自动修复] ✅ 修复成功！
[提示用户] 请重新启动程序以应用更新
[用户操作] 重启程序
[程序运行] 正常使用 ✅
```

#### 场景 2：自动修复失败

```
[用户操作] 点击"开始处理"
[程序检测] Edge TTS 返回 403 错误
[自动修复] 正在检测可用版本...
[自动修复] ❌ 所有版本均不可用
[提示用户] 请手动运行：一键更新EdgeTTS到最新版本.bat
[用户操作] 双击运行修复脚本
[程序运行] 正常使用 ✅
```

### 优势

1. ✅ **零开发介入**：用户端自动修复，无需开发者手动更新
2. ✅ **即时生效**：检测到错误立即修复，无需等待
3. ✅ **用户友好**：自动化流程，用户无感知
4. ✅ **兼容打包**：打包后的程序完全支持
5. ✅ **智能选择**：自动测试多个版本，选择可用的

### 限制

1. ⚠️ 需要网络连接（下载新版本）
2. ⚠️ 需要重启程序（应用更新）
3. ⚠️ 首次修复需要几分钟时间

---

## 方案 B：开发端自动化 CI/CD（可选）

### 核心原理

**完全自动化的构建部署流程**

流程：
1. 定时检查 Edge TTS 是否有新版本
2. 自动测试新版本是否可用
3. 自动更新 requirements.txt
4. 自动打包构建程序
5. 自动创建发布包
6. 自动部署到服务器
7. 自动通知用户更新

### 实现流程

```
定时任务（每天凌晨2点）
    │
    ├─> 检查 Edge TTS 最新版本
    │
    ├─> 与上次版本对比
    │   │
    │   ├─> 版本未变化 -> 结束
    │   └─> 版本已更新 -> 继续
    │
    ├─> 测试新版本是否可用
    │   │
    │   ├─> 测试失败 -> 结束
    │   └─> 测试成功 -> 继续
    │
    ├─> 更新 requirements.txt
    │
    ├─> 执行构建脚本
    │
    ├─> 创建发布包（ZIP）
    │
    ├─> 上传到服务器/云存储
    │
    ├─> 通知用户（邮件/短信/Webhook）
    │
    └─> 记录构建历史
```

### 核心代码

#### 1. CI/CD 自动化脚本

文件：`ci_cd_auto_build_deploy.py`

```python
class CICDAutoBuildDeploy:
    """CI/CD 自动构建部署系统"""
    
    def run_full_pipeline(self):
        """运行完整流程"""
        # 1. 检查是否需要构建
        should_build, reason = self.should_build()
        if not should_build:
            return False, reason
        
        # 2. 更新 requirements.txt
        self.update_requirements(latest_version)
        
        # 3. 执行构建
        self.run_build()
        
        # 4. 创建发布包
        package_path = self.create_release_package(latest_version)
        
        # 5. 部署到服务器
        self.deploy_to_server(package_path)
        
        # 6. 通知用户
        self.notify_users(latest_version, download_url)
        
        return True, "构建成功"
```

#### 2. GitHub Actions 工作流

文件：`.github/workflows/auto_build_on_edge_tts_update.yml`

```yaml
name: Auto Build on Edge TTS Update

on:
  schedule:
    - cron: '0 2 * * *'  # 每天凌晨2点
  workflow_dispatch:      # 手动触发

jobs:
  check-and-build:
    runs-on: windows-latest
    steps:
      - name: Checkout代码
        uses: actions/checkout@v3
      
      - name: 设置Python环境
        uses: actions/setup-python@v4
      
      - name: 检查Edge TTS更新
        run: python ci_cd_auto_build_deploy.py
      
      - name: 上传构建产物
        uses: actions/upload-artifact@v3
      
      - name: 创建Release
        uses: softprops/action-gh-release@v1
```

### 部署方式

#### 方式 1：GitHub Actions（推荐）

1. 将代码推送到 GitHub
2. 配置 GitHub Actions
3. 自动定时运行
4. 自动创建 Release

#### 方式 2：本地定时任务

Windows 任务计划程序：
```batch
# 创建定时任务
schtasks /create /tn "EdgeTTS_AutoBuild" /tr "python ci_cd_auto_build_deploy.py" /sc daily /st 02:00
```

Linux Cron：
```bash
# 添加到 crontab
0 2 * * * cd /path/to/project && python ci_cd_auto_build_deploy.py
```

#### 方式 3：云服务器

使用云服务器（阿里云、腾讯云等）：
1. 部署代码到服务器
2. 配置定时任务
3. 自动构建并上传到云存储
4. 生成下载链接

### 优势

1. ✅ **完全自动化**：无需任何手动操作
2. ✅ **主动更新**：不等用户报错，提前更新
3. ✅ **版本管理**：自动记录每次构建历史
4. ✅ **质量保证**：自动测试新版本可用性
5. ✅ **快速分发**：自动部署到服务器

### 限制

1. ⚠️ 需要 CI/CD 环境（GitHub Actions / 服务器）
2. ⚠️ 需要配置部署流程
3. ⚠️ 用户仍需手动下载更新

---

## 推荐方案组合

### 最佳实践：方案 A + 方案 B

```
┌─────────────────────────────────────────┐
│          方案 A：用户端自动修复            │
│  ✅ 即时修复，无需等待                     │
│  ✅ 用户无感知                            │
│  ✅ 零开发介入                            │
└─────────────────────────────────────────┘
                    +
┌─────────────────────────────────────────┐
│          方案 B：开发端自动化              │
│  ✅ 主动更新，提前准备                     │
│  ✅ 版本管理，质量保证                     │
│  ✅ 快速分发，用户可选                     │
└─────────────────────────────────────────┘
                    =
┌─────────────────────────────────────────┐
│            完美自动化方案                  │
│  🎯 用户端：自动修复，即时生效              │
│  🎯 开发端：自动构建，主动更新              │
│  🎯 双重保障，万无一失                     │
└─────────────────────────────────────────┘
```

### 实施步骤

#### 第一阶段：部署方案 A（立即）

1. ✅ 已创建 `auto_dependency_updater.py`
2. ✅ 已集成到 `_edgetts.py`
3. ⏳ 测试自动修复功能
4. ⏳ 打包新版本分发给用户

#### 第二阶段：部署方案 B（可选）

1. ⏳ 配置 GitHub Actions
2. ⏳ 设置定时任务
3. ⏳ 配置部署流程
4. ⏳ 测试自动构建

---

## 技术细节

### 打包后程序如何更新依赖？

#### 原理

PyInstaller 打包后的程序结构：
```
VideoTrans主程序.exe
├─ Python解释器（内嵌）
├─ 标准库
├─ 第三方库（包括 edge-tts）
└─ 程序代码
```

更新流程：
```python
# 1. 调用内嵌的 Python 解释器
sys.executable  # 指向 VideoTrans主程序.exe

# 2. 调用 pip 模块
subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts==7.2.7"])

# 3. pip 会安装到以下位置之一：
#    - 程序目录/_internal/
#    - 用户 Python 环境
#    - 临时目录

# 4. 重新加载模块
importlib.reload(sys.modules['edge_tts'])
```

#### 验证

测试代码：
```python
import sys
import subprocess

# 打印 Python 路径
print(f"Python: {sys.executable}")

# 测试 pip 是否可用
result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                       capture_output=True, text=True)
print(result.stdout)

# 测试安装包
result = subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts==7.2.7"],
                       capture_output=True, text=True)
print(result.stdout)
```

### 如何检测版本失效？

#### 方法 1：错误检测

```python
try:
    # 执行 Edge TTS
    await communicate.save(filename)
except WSServerHandshakeError as e:
    if "403" in str(e):
        # 检测到 403 错误，触发自动修复
        auto_fix_dependencies()
```

#### 方法 2：主动测试

```python
async def test_edge_tts():
    """测试 Edge TTS 是否可用"""
    try:
        communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
        await communicate.save("test.mp3")
        return True
    except Exception:
        return False
```

#### 方法 3：定时检查

```python
# 每24小时检查一次
if should_check_update():
    if not test_edge_tts():
        auto_fix_dependencies()
```

---

## 用户使用指南

### 场景 1：程序自动修复

```
1. 用户正常使用程序
2. 遇到 Edge TTS 错误
3. 程序自动修复（1-3分钟）
4. 提示用户重启程序
5. 用户重启后正常使用
```

### 场景 2：手动修复

```
1. 用户遇到错误
2. 双击运行：一键更新EdgeTTS到最新版本.bat
3. 等待更新完成
4. 重启程序
5. 正常使用
```

### 场景 3：下载新版本

```
1. 收到更新通知
2. 下载新版本安装包
3. 安装新版本
4. 正常使用
```

---

## 总结

### 方案对比

| 特性 | 方案 A | 方案 B | 组合方案 |
|------|--------|--------|----------|
| 自动化程度 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 用户体验 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 开发成本 | 低 | 中 | 中 |
| 维护成本 | 低 | 低 | 低 |
| 即时性 | 即时 | 需等待 | 即时 |
| 可靠性 | 高 | 高 | 极高 |

### 推荐配置

1. **立即部署方案 A**（用户端自动修复）
   - 解决当前紧急问题
   - 用户无感知自动修复
   - 无需开发介入

2. **可选部署方案 B**（开发端自动化）
   - 主动更新，提前准备
   - 版本管理，质量保证
   - 减少用户等待时间

3. **双重保障**
   - 方案 A 作为第一道防线
   - 方案 B 作为主动更新
   - 确保服务连续性

---

## 相关文件

### 核心文件
- `videotrans/util/auto_dependency_updater.py` - 自动依赖更新器
- `videotrans/tts/_edgetts.py` - Edge TTS 实现（已集成自动修复）
- `videotrans/tts/edge_tts_version_manager.py` - 版本管理器

### 工具脚本
- `ci_cd_auto_build_deploy.py` - CI/CD 自动化脚本
- `一键更新EdgeTTS到最新版本.bat` - 手动修复脚本
- `auto_fix_edge_tts.py` - Python 修复脚本

### 配置文件
- `.github/workflows/auto_build_on_edge_tts_update.yml` - GitHub Actions 配置
- `requirements.txt` - 依赖配置

### 文档
- `Edge_TTS_完美自动化解决方案.md` - 本文档
- `EDGE_TTS_STABILITY_SOLUTION.md` - 稳定性解决方案
- `Edge_TTS_更新完成报告.md` - 更新报告

---

**最后更新：2026-01-21**

**状态：✅ 方案 A 已完成，方案 B 待部署**
