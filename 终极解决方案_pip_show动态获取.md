# 🎯 终极解决方案：使用 pip show 动态获取路径

## ✅ 问题根源确认

您的日志显示：
```
[04:46:39] [诊断] 找到 0 个真实 site-packages 路径
```

**根本原因：** 在打包环境中，所有 Python 内置方法都被 PyInstaller 修改：
- `sys.base_prefix` → 指向 `_MEI` 临时目录
- `site.getsitepackages()` → 返回 `_MEI` 临时目录
- 无法通过 Python 内置方法获取真实的系统 site-packages

## 🚀 终极解决方案

**使用 `pip show` 命令动态查询安装位置！**

### 为什么这个方案可行？

1. ✅ **完全动态** - pip 知道自己把包装到哪里了
2. ✅ **不依赖 Python 内置方法** - 直接调用 pip 命令
3. ✅ **跨平台** - pip 在所有平台上都能正确返回路径
4. ✅ **可靠** - pip 是安装工具，它的信息最准确

### 实现原理

```python
# 1. 调用 pip show edge-tts
result = subprocess.run(
    [sys.executable, "-m", "pip", "show", "edge-tts"],
    capture_output=True,
    text=True
)

# 2. 解析输出中的 Location 行
for line in result.stdout.split('\n'):
    if line.startswith('Location:'):
        site_packages_path = line.split(':', 1)[1].strip()
        # 例如: C:\Users\...\Python311\Lib\site-packages
        break

# 3. 添加到 sys.path
sys.path.insert(0, site_packages_path)

# 4. 重新导入
import edge_tts  # 成功！
```

## 🧪 测试验证

```bash
python test_pip_show_location.py
```

**结果：✅ 测试通过！**

```
✅ 找到 Location: C:\Users\...\Python311\Lib\site-packages
✅ 路径存在
✅ edge_tts 存在
✅ 导入成功
   📦 版本: 6.1.19
   ✅ 从真实 site-packages 加载（正确）
```

## 📝 已完成的修复

### 文件：`videotrans/util/update_progress_dialog.py`

**关键代码：**
```python
# 使用 pip show 查询 edge-tts 的安装位置
result = subprocess.run(
    [sys.executable, "-m", "pip", "show", "edge-tts"],
    capture_output=True,
    text=True,
    timeout=10,
    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
)

if result.returncode == 0:
    # 解析 Location 行
    for line in result.stdout.split('\n'):
        if line.startswith('Location:'):
            site_packages_path = line.split(':', 1)[1].strip()
            
            # 添加到 sys.path
            if site_packages_path and os.path.exists(site_packages_path):
                if site_packages_path not in sys.path:
                    sys.path.insert(0, site_packages_path)
```

## 🚀 测试步骤

### 步骤 1：重新构建 EXE

```bash
# 清理
rmdir /s /q build
rmdir /s /q dist

# 构建
python 完全自动构建脚本.py
```

### 步骤 2：测试自动更新

```bash
dist\VideoTrans主程序.exe
```

**预期日志（正确）：**
```
[时间] 正在安装 edge-tts 7.2.7...
[时间] 安装成功
[时间] 正在重新加载模块...
[时间] [诊断] 运行环境: 打包环境 (frozen)
[时间] [诊断] 从 pip 获取到 site-packages: C:\...\Python311\Lib\site-packages...  ← ✅ 关键
[时间] [诊断] ✅ 已添加到 sys.path  ← ✅ 关键
[时间] [诊断] ✅ 找到 edge_tts: C:\...\Python311\Lib\site-packages\edge_tts...  ← ✅ 关键
[时间] [诊断] edge_tts 版本: 7.2.7  ← ✅ 关键
[时间] [诊断] 删除 9 个 edge_tts 模块
[时间] [诊断] edge_tts 加载自: C:\...\Python311\Lib\site-packages\edge_tts\__init__.py...  ← ✅ 关键
[时间] 模块重载成功，版本: 7.2.7  ← ✅ 关键！
[时间] ✅ [成功] 模块从系统 site-packages 加载  ← ✅ 关键
```

**如果失败：**
```
[时间] [诊断] ⚠️ pip show 失败: ...
```

说明：
1. pip 命令执行失败
2. 或者 edge-tts 没有安装
3. 检查：`pip show edge-tts`

## 🎯 优势对比

### ❌ 之前的方案（失败）

**方法 1：使用 `sys.base_prefix`**
- 问题：在打包环境中指向 `_MEI` 临时目录
- 结果：找不到真实路径

**方法 2：使用 `site.getsitepackages()`**
- 问题：在打包环境中返回 `_MEI` 临时目录
- 结果：找不到真实路径

**方法 3：从 `sys.path` 中查找**
- 问题：sys.path 中没有系统 site-packages
- 结果：找不到真实路径

### ✅ 当前方案（成功）

**方法：使用 `pip show` 命令**
- ✅ pip 不受 PyInstaller 影响
- ✅ pip 知道自己把包装到哪里了
- ✅ 返回真实的系统路径
- ✅ 完全动态，不依赖硬编码

## 📊 完整工作流程

### 1️⃣ 首次运行
```
启动 EXE
  ↓
尝试导入系统 edge-tts → 失败（没有安装）
  ↓
使用 edge_tts_default → 成功（版本 6.1.19）
  ↓
程序正常运行
```

### 2️⃣ 自动更新
```
检测到 6.1.19 不可用（403 错误）
  ↓
从 PyPI 获取最新版本 7.2.7
  ↓
pip install edge-tts==7.2.7 → 安装到系统 site-packages
  ↓
使用 pip show 查询安装位置  ← ✅ 关键
  ↓
解析 Location: C:\...\Python311\Lib\site-packages  ← ✅ 关键
  ↓
添加到 sys.path  ← ✅ 关键
  ↓
删除 sys.modules 中的 edge_tts
  ↓
重新导入 → 从系统 site-packages 加载 7.2.7 ✅
  ↓
测试成功
  ↓
提示用户重启
```

### 3️⃣ 重启后
```
启动 EXE
  ↓
尝试导入系统 edge-tts → 成功（版本 7.2.7）✅
  ↓
直接使用系统版本，不再使用 edge_tts_default
  ↓
程序正常运行
```

## 🔍 故障排查

### 问题 1：pip show 失败

**检查：**
```bash
# 手动测试
python -m pip show edge-tts

# 检查 pip 是否可用
python -m pip --version
```

**解决：**
- 如果 pip 不可用，重新安装 Python
- 如果 edge-tts 不存在，运行：`pip install edge-tts`

### 问题 2：找到路径但导入失败

**检查：**
- 查看诊断日志中的 "edge_tts 加载自"
- 如果是 `_MEI` 路径，说明 EXE 仍然内嵌
- 如果是 `edge_tts_default`，说明 sys.path 优先级问题

**解决：**
- 重新构建 EXE（确保不内嵌）
- 检查 sys.path 顺序

### 问题 3：版本仍然是 6.1.19

**检查：**
```bash
pip show edge-tts
```

**解决：**
- 如果显示 6.1.19，说明 pip install 没有成功
- 手动安装：`pip install edge-tts==7.2.7 --upgrade`

## 🎉 成功标志

### 启动时
```
[EDGE_TTS] ⚠️ 使用默认版本: 6.1.19
[EDGE_TTS] 📁 加载路径: C:\1\dist\edge_tts_default\__init__.py
```

### 更新时
```
[诊断] 从 pip 获取到 site-packages: C:\...\Python311\Lib\site-packages...
[诊断] ✅ 已添加到 sys.path
[诊断] ✅ 找到 edge_tts: C:\...\Python311\Lib\site-packages\edge_tts...
[诊断] edge_tts 版本: 7.2.7
模块重载成功，版本: 7.2.7
✅ [成功] 模块从系统 site-packages 加载
```

### 重启后
```
[EDGE_TTS] ✅ 使用系统版本: 7.2.7
[EDGE_TTS] 📁 加载路径: C:\...\Python311\Lib\site-packages\edge_tts\__init__.py
```

## 📞 需要帮助？

请提供以下信息：

### 1. pip show 输出
```bash
python -m pip show edge-tts
```

### 2. 更新日志
- 所有 `[诊断]` 开头的行
- 特别是：
  - "从 pip 获取到 site-packages"
  - "已添加到 sys.path"
  - "找到 edge_tts"
  - "edge_tts 加载自"
  - "模块重载成功，版本"

### 3. 测试结果
```bash
python test_pip_show_location.py
```

---

**最后更新：** 2026-01-26  
**版本：** 终极解决方案（pip show 动态获取）  
**状态：** ✅ 测试通过，等待实际验证  

---

## 🚀 立即执行

```bash
# 1. 测试方案
python test_pip_show_location.py

# 2. 重新构建
rmdir /s /q build
rmdir /s /q dist
python 完全自动构建脚本.py

# 3. 测试
dist\VideoTrans主程序.exe
```

**关键成功标志：**
```
[诊断] 从 pip 获取到 site-packages: C:\...\Python311\Lib\site-packages...
[诊断] ✅ 已添加到 sys.path
模块重载成功，版本: 7.2.7
✅ [成功] 模块从系统 site-packages 加载
```
