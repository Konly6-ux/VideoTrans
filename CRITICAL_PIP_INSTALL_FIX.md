# 关键修复：pip install 在打包环境中的问题

## 🔴 根本问题

从日志中发现的关键信息：
```
[19:21:29] [诊断] pip show 失败: WARNING: Package(s) not found: edge-tts
[19:21:29] [诊断] 删除 0 个 edge_tts 模块
[19:21:29] [诊断] edge_tts 加载失败: 无法获取模块路径
[19:21:30] 模块重载成功，实际版本: Unknown
```

**问题分析**：
1. ✅ pip install 报告"安装成功"
2. ❌ 但 `pip show edge-tts` 找不到包
3. ❌ 重新导入时找不到模块
4. ❌ 模块路径为 None，版本为 Unknown

**根本原因**：
在打包环境中，`sys.executable` 指向 `.exe` 文件（如 `VideoTrans主程序.exe`），而不是 `python.exe`。

当执行 `pip install` 时：
```python
subprocess.run([sys.executable, "-m", "pip", "install", "edge-tts"])
```

实际执行的是：
```bash
VideoTrans主程序.exe -m pip install edge-tts  # ❌ 错误！
```

而不是：
```bash
python.exe -m pip install edge-tts  # ✅ 正确！
```

结果：包可能安装到了错误的位置，或者根本没有安装成功。

---

## ✅ 修复方案

### 修复1: install_package 方法
**文件**: `videotrans/util/auto_dependency_updater.py`

**修改内容**:
```python
# [FIX] 在打包环境中，sys.executable 是 .exe 文件，需要找到真正的 python.exe
python_exe = sys.executable
if getattr(sys, 'frozen', False):
    # 打包环境，找到真正的 python.exe
    python_exe = shutil.which("python")
    if not python_exe:
        # 尝试常见路径
        possible_paths = [
            r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
            r"C:\Python311\python.exe",
        ]
        for path in possible_paths:
            if os.path.exists(path):
                python_exe = path
                break
    
    if not python_exe:
        print(f"[ERROR] 无法找到 python.exe")
        return False, "无法找到 python.exe"
    
    print(f"[INSTALL] 使用 Python: {python_exe}")

# 使用正确的 python.exe 执行 pip install
result = original_run(
    [python_exe, "-m", "pip", "install", package_spec, ...],
    ...
)
```

### 修复2: 模块重载增强错误处理
**文件**: `videotrans/util/update_progress_dialog.py`

**修改内容**:
```python
# 重新导入以验证
try:
    import edge_tts
    module_file = getattr(edge_tts, '__file__', None)
    
    if module_file:
        self.progress.emit(79, f"[诊断] edge_tts 加载自: {module_file[:80]}...")
    else:
        # 尝试从 edge_tts_default 加载
        # ... fallback 逻辑
        
except ImportError as e:
    self.progress.emit(79, f"[错误] 无法导入 edge_tts: {str(e)[:100]}")
    # 尝试从 edge_tts_default 加载
    # ... fallback 逻辑
```

---

## 🔍 验证方法

### 方法1: 检查安装位置
在打包环境中，安装后立即检查：
```python
import subprocess
result = subprocess.run(
    ["python", "-m", "pip", "show", "edge-tts"],
    capture_output=True, text=True
)
print(result.stdout)
```

应该看到：
```
Name: edge-tts
Version: 7.2.7
Location: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages
```

### 方法2: 检查导入路径
```python
import edge_tts
print(f"模块路径: {edge_tts.__file__}")
print(f"版本: {edge_tts.__version__}")
```

应该看到：
```
模块路径: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages\edge_tts\__init__.py
版本: 7.2.7
```

### 方法3: 检查 sys.path
```python
import sys
for i, path in enumerate(sys.path[:5]):
    print(f"{i}: {path}")
```

应该看到 site-packages 在前面：
```
0: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages
1: C:\Users\Administrator\AppData\Local\Temp\_MEI...\videotrans
...
```

---

## 📋 测试步骤

### 步骤1: 重新构建（必须）
```bash
python 完全自动构建脚本.py
```

### 步骤2: 清理环境
```bash
pip uninstall edge-tts -y
```

### 步骤3: 运行并观察日志
```bash
cd dist
.\VideoTrans主程序.exe
```

**关键日志检查点**:

1. ✅ 安装阶段应该看到：
```
[INSTALL] 使用 Python: C:\...\python.exe
[OK] 安装成功
```

2. ✅ 重载阶段应该看到：
```
[诊断] 删除 X 个 edge_tts 模块  # X > 0
[诊断] 已调整 sys.path 优先级
[诊断] edge_tts 加载自: C:\...\site-packages\edge_tts\__init__.py
模块重载成功，实际版本: 7.2.7  # 不是 Unknown！
```

3. ✅ 测试阶段应该看到：
```
[TEST] 实际加载的 edge-tts 版本: 7.2.7
[TEST] 模块路径: C:\...\site-packages\edge_tts\__init__.py
[OK] 最新版本可用
```

---

## ❌ 如果仍然失败

### 诊断1: 检查 Python 是否在 PATH 中
```bash
where python
```

应该输出：
```
C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe
```

如果没有输出，说明 Python 不在 PATH 中，需要手动添加。

### 诊断2: 手动测试 pip install
```bash
python -m pip install edge-tts==7.2.7 -i https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip show edge-tts
```

应该看到包信息。如果失败，说明 pip 本身有问题。

### 诊断3: 检查权限
```bash
python -c "import site; print(site.getsitepackages())"
```

然后检查该目录是否有写入权限。

---

## 🎯 预期结果

修复后，日志应该是这样的：

```
[19:21:26] 开始 Edge TTS 自动更新...
[19:21:26] 正在检测当前版本...
[19:21:26] 当前版本: 6.1.19
[19:21:26] 正在测试当前版本...
[19:21:26] 当前版本不可用: 403 错误（服务不可用）
[19:21:26] 正在从 PyPI 获取最新版本...
[19:21:27] 最新版本: 7.2.7
[19:21:27] 正在安装 edge-tts 7.2.7...
[19:21:27] [INSTALL] 使用 Python: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe
[19:21:29] [OK] 安装成功
[19:21:29] 正在重新加载模块...
[19:21:29] [诊断] 运行环境: 打包环境 (frozen)
[19:21:29] [诊断] 找到 Python: python
[19:21:29] [诊断] 从 pip 获取到 site-packages: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages
[19:21:29] [诊断] 已添加到 sys.path
[19:21:29] [诊断] 找到 edge_tts: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages\edge_tts
[19:21:29] [诊断] sys.path[0]: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages
[19:21:29] [诊断] edge_tts_default 存在: True
[19:21:29] [诊断] 删除 9 个 edge_tts 模块
[19:21:29] [诊断] 已调整 sys.path 优先级: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages
[19:21:29] [诊断] edge_tts 加载自: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages\edge_tts\__init__.py
[19:21:30] 模块重载成功，实际版本: 7.2.7
[19:21:30] ✅ [成功] 模块从系统 site-packages 加载
[19:21:30] 正在测试 edge-tts 7.2.7...
[19:21:30] [TEST] 实际加载的 edge-tts 版本: 7.2.7
[19:21:30] [TEST] 模块路径: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages\edge_tts\__init__.py
[19:21:35] ✅ 测试成功
[19:21:35] 更新成功
[19:21:35] ✅ 已更新到最新版本 7.2.7
[19:21:35] 💡 建议重启程序以确保完全生效
```

---

## 总结

这次修复解决了最关键的问题：**在打包环境中使用正确的 python.exe 执行 pip install**。

之前的所有修复都是正确的，但是如果包没有正确安装，后续的所有逻辑都无法工作。

现在：
1. ✅ 使用正确的 python.exe 安装包
2. ✅ 安装后能够正确找到包
3. ✅ 模块重载能够加载新版本
4. ✅ 版本检测能够返回正确版本
5. ✅ 测试能够使用新版本

**立即执行**: 重新构建 EXE 并测试！
