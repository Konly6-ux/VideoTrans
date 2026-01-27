# 关键修复：打包环境中的 sys.executable 问题

## 问题根源

在打包环境中，`sys.executable` 指向的是 `.exe` 文件本身，而不是 `python.exe`！

```python
# 开发环境
sys.executable = "C:\\Python311\\python.exe"  ← 可以执行 Python 代码

# 打包环境
sys.executable = "D:\\1\\dist\\VideoTrans主程序.exe"  ← 不能执行 Python 代码！
```

### 错误日志
```
[17:19:54] [诊断] 调整 sys.path 失败: Command '['D:\\1\\dist\\VideoTrans主程序.exe', '-c', 'import si
```

这就是为什么模块重载后仍然加载旧版本的原因！

## 解决方案

### 1. 在 sp.py 中找到真正的 python.exe

```python
if getattr(sys, 'frozen', False):
    import shutil
    
    # 方法1：从 PATH 中查找
    python_exe = shutil.which("python")
    
    # 方法2：检查常见路径
    if not python_exe:
        possible_paths = [
            r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
            r"C:\Python311\python.exe",
        ]
        for path in possible_paths:
            if os.path.exists(path):
                python_exe = path
                break
    
    # 使用找到的 python.exe 获取 site-packages
    if python_exe:
        result = subprocess.run(
            [python_exe, '-c', 'import site; print(site.getsitepackages()[0])'],
            ...
        )
```

### 2. 在 auto_dependency_updater.py 中同样修复

```python
if getattr(sys, 'frozen', False):
    import shutil
    
    # 找到真正的 python.exe
    python_exe = shutil.which("python")
    if not python_exe:
        # 尝试常见路径
        ...
    
    if python_exe:
        result = original_run(
            [python_exe, '-c', 'import site; print(site.getsitepackages()[0])'],
            ...
        )
```

### 3. 在 update_progress_dialog.py 中同样修复

同样的修复逻辑。

## 为什么之前的测试成功了？

在开发环境中测试时：
- `sys.frozen = False`（模拟的）
- 但 `sys.executable` 仍然是 `python.exe`
- 所以测试通过了

在真正的打包环境中：
- `sys.frozen = True`
- `sys.executable = "VideoTrans主程序.exe"`
- 无法执行 Python 代码，导致失败

## 其他修复

### 修复编码错误

```python
# 修改前
print("⚠️ Numba未安装，跳过相关优化")

# 修改后
print("[WARN] Numba not installed, skipping optimizations")
```

在打包环境中，Windows 使用 GBK 编码，无法处理表情符号。

## 测试方法

### 1. 重新构建 EXE
```bash
python 完全自动构建脚本.py
```

### 2. 运行打包后的程序
```bash
dist\VideoTrans主程序.exe
```

### 3. 触发自动更新

当检测到 Edge TTS 不可用时，会自动触发更新。

### 预期结果

**修复前**：
```
[17:19:54] [诊断] 调整 sys.path 失败: Command '['D:\\1\\dist\\VideoTrans主程序.exe', '-c', 'import si
[17:19:54] 模块重载成功，实际版本: 6.1.19  ← 失败：仍然是旧版本
```

**修复后**：
```
[17:19:54] [诊断] 找到 Python: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe
[17:19:54] [诊断] 已调整 sys.path 优先级: C:\Users\Administrator\AppData\Local\Programs\Python\Python311\Lib\site-packages
[17:19:54] 模块重载成功，实际版本: 7.2.7  ← 成功：加载了新版本
[17:19:55] ✅ 测试成功 (版本: 7.2.7)
```

## 关键点

1. **sys.executable 在打包环境中不是 python.exe**
   - 必须使用 `shutil.which("python")` 或检查常见路径

2. **必须找到真正的 python.exe**
   - 才能执行 `python -c "import site; print(site.getsitepackages()[0])"`

3. **这是方案三能否成功的关键**
   - 如果找不到 python.exe，就无法获取正确的 site-packages 路径
   - 就无法加载新安装的 edge-tts 版本

## 总结

这是一个非常关键的修复！之前的代码在开发环境中测试正常，但在真正的打包环境中会失败，因为：

1. ❌ `sys.executable` 在打包环境中是 `.exe` 文件
2. ❌ 无法执行 `[sys.executable, '-c', 'import site...']`
3. ❌ 无法获取正确的 site-packages 路径
4. ❌ 无法加载新安装的 edge-tts 版本

现在修复后：

1. ✅ 使用 `shutil.which("python")` 找到真正的 python.exe
2. ✅ 可以执行 `[python_exe, '-c', 'import site...']`
3. ✅ 可以获取正确的 site-packages 路径
4. ✅ 可以加载新安装的 edge-tts 版本

**这才是方案三真正可行的关键！**
