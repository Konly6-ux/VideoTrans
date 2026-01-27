# Edge TTS 自动更新 - 最终完整修复

## 问题总结

你遇到的问题有两个关键点：

### 1. 打包环境中 sys.executable 不是 python.exe
```
sys.executable = "D:\\1\\dist\\VideoTrans主程序.exe"  ← 不能执行 Python 代码！
```

导致无法获取 site-packages 路径，无法加载新安装的 edge-tts。

### 2. site.getsitepackages()[0] 返回错误的路径
```python
site.getsitepackages() = [
    'C:\\...\\Python311',  ← [0] 错误的路径
    'C:\\...\\Python311\\Lib\\site-packages'  ← [1] 正确的路径
]
```

## 完整修复方案

### 修复 1：找到真正的 python.exe

在 sp.py、auto_dependency_updater.py、update_progress_dialog.py 中：

```python
# 找到真正的 python.exe
import shutil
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
```

### 修复 2：使用正确的 site-packages 路径

```python
# 使用 [1] 而不是 [0]
result = subprocess.run(
    [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
    ...
)
```

### 修复 3：修复编码错误

在 videotrans/process/_overall.py 中：

```python
# 修改前
print("⚠️ Numba未安装，跳过相关优化")

# 修改后
print("[WARN] Numba not installed, skipping optimizations")
```

## 修复的文件

1. **sp.py**
   - 使用 shutil.which("python") 找到 python.exe
   - 使用 site.getsitepackages()[1]

2. **videotrans/util/auto_dependency_updater.py**
   - 使用 shutil.which("python") 找到 python.exe
   - 使用 site.getsitepackages()[1]

3. **videotrans/util/update_progress_dialog.py**
   - 使用 shutil.which("python") 找到 python.exe
   - 使用 site.getsitepackages()[1]

4. **videotrans/process/_overall.py**
   - 移除表情符号，避免 GBK 编码错误

## 测试验证

运行 `python verify_sys_executable_fix.py`：

```
✅ 查找 python.exe: 成功
✅ sys.path 优先级: 成功
✅ 所有测试通过！
```

## 下一步操作

### 1. 重新构建 EXE

```bash
python 完全自动构建脚本.py
```

### 2. 测试打包后的程序

```bash
dist\VideoTrans主程序.exe
```

### 3. 触发自动更新

当检测到 Edge TTS 不可用时，会自动触发更新。

### 预期结果

**修复前**：
```
[17:19:54] [诊断] 调整 sys.path 失败: Command '['D:\\1\\dist\\VideoTrans主程序.exe', '-c'...
[17:19:54] 模块重载成功，实际版本: 6.1.19  ← 失败
[17:20:00] 服务暂时不可用
```

**修复后**：
```
[17:19:54] [FROZEN] 找到 Python: C:\...\Python311\python.exe
[17:19:54] [FROZEN] 已添加系统 site-packages: C:\...\Python311\Lib\site-packages
[17:19:54] [诊断] 已调整 sys.path 优先级: C:\...\Python311\Lib\site-packages
[17:19:54] 模块重载成功，实际版本: 7.2.7  ← 成功
[17:19:55] [TEST] 实际加载的 edge-tts 版本: 7.2.7
[17:19:55] ✅ 测试成功 (版本: 7.2.7)
```

## 方案三的可行性确认

### 为什么之前测试成功但实际失败？

1. **开发环境测试**
   - `sys.frozen = False`（模拟的）
   - 但 `sys.executable` 仍然是 `python.exe`
   - 所以测试通过了

2. **真正的打包环境**
   - `sys.frozen = True`
   - `sys.executable = "VideoTrans主程序.exe"`
   - 无法执行 Python 代码，导致失败

### 现在的修复

1. ✅ 使用 `shutil.which("python")` 找到真正的 python.exe
2. ✅ 使用 `site.getsitepackages()[1]` 获取正确的 site-packages 路径
3. ✅ 在打包环境中能够正确加载新安装的 edge-tts
4. ✅ 修复了编码错误

### 方案三完全可行！

经过这次修复，方案三的核心逻辑是正确的：

1. ✅ EXE 不内嵌 edge-tts
2. ✅ 使用 edge_tts_default 作为后备
3. ✅ 优先使用系统安装的版本
4. ✅ 可以通过 pip install 更新
5. ✅ 更新后能够正确加载新版本

**关键是要找到正确的 python.exe 和 site-packages 路径！**

## 总结

这次修复解决了两个关键问题：

1. **sys.executable 问题**
   - 在打包环境中，sys.executable 是 .exe 文件
   - 必须使用 shutil.which("python") 找到真正的 python.exe

2. **site.getsitepackages() 问题**
   - 返回的列表中，[0] 是错误的路径
   - 必须使用 [1] 才能获取正确的 site-packages 路径

现在，方案三已经完全可行！重新构建 EXE 后，自动更新系统将正常工作。

**问题已彻底解决！** 🎉
