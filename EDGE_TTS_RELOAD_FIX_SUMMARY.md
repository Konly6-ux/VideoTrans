# Edge TTS 模块重载修复总结

## 问题诊断

### 症状
根据日志显示：
```
[16:25:03] 模块重载成功，版本: 6.1.19
[16:25:03] ✅ [成功] 模块从系统 site-packages 加载
[16:25:03] 正在测试 edge-tts 7.2.7...
[16:25:04] 服务暂时不可用
```

**核心问题**：
- 安装了 7.2.7 版本
- 但模块重载后显示的是 6.1.19 版本
- 测试时却说在测试 7.2.7 版本
- 实际上测试的是旧版本 6.1.19，所以失败

### 根本原因

1. **sys.path 优先级问题**
   - sp.py 中设置的 site-packages 路径不正确
   - 使用了 `exe_dir/site-packages` 而不是真正的系统 site-packages
   - 导致即使安装了新版本，也无法正确加载

2. **模块重载不彻底**
   - 只删除了 `edge_tts` 主模块
   - 没有删除所有 `edge_tts.*` 子模块
   - 导致重新导入时仍然使用缓存的旧模块

3. **edge_tts_default 优先级过高**
   - sp.py 中将 edge_tts_default 添加到 sys.path 开头
   - 导致系统安装的版本被默认版本覆盖

## 修复方案

### 1. 修复 sp.py 中的 site-packages 路径

**修改前**：
```python
if getattr(sys, 'frozen', False):
    import os
    exe_dir = os.path.dirname(sys.executable)
    site_packages_dir = os.path.join(exe_dir, 'site-packages')
    
    if os.path.exists(site_packages_dir):
        sys.path.insert(0, site_packages_dir)
```

**修改后**：
```python
if getattr(sys, 'frozen', False):
    import os
    import subprocess
    
    # 获取真正的系统 site-packages 路径
    try:
        result = subprocess.run(
            [sys.executable, '-c', 'import site; print(site.getsitepackages()[0])'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            site_packages_dir = result.stdout.strip()
            
            if os.path.exists(site_packages_dir):
                # 确保在 sys.path 最前面
                if site_packages_dir in sys.path:
                    sys.path.remove(site_packages_dir)
                sys.path.insert(0, site_packages_dir)
                print(f"[FROZEN] 已添加系统 site-packages: {site_packages_dir}")
    except Exception as e:
        print(f"[FROZEN] 获取 site-packages 异常: {e}")
```

### 2. 修复 edge_tts_default 优先级

**修改前**：
```python
if _parent_dir not in _edge_sys.path:
    _edge_sys.path.insert(0, _parent_dir)  # 添加到开头
```

**修改后**：
```python
if _parent_dir not in _edge_sys.path:
    _edge_sys.path.append(_parent_dir)  # 添加到末尾
```

**原因**：
- 系统安装的版本应该优先于默认版本
- 将默认版本放在 sys.path 末尾作为后备

### 3. 修复模块重载逻辑

**修改前**：
```python
if 'edge_tts' in sys.modules:
    del sys.modules['edge_tts']

import edge_tts
```

**修改后**：
```python
# 删除所有 edge_tts 相关模块（包括子模块）
modules_to_remove = [key for key in list(sys.modules.keys()) if key.startswith('edge_tts')]
for module_name in modules_to_remove:
    del sys.modules[module_name]

# 在打包环境中，确保 sys.path 优先级正确
if getattr(sys, 'frozen', False):
    import subprocess
    try:
        original_run = getattr(subprocess, '_original_run', subprocess.run)
        result = original_run(
            [sys.executable, '-c', 'import site; print(site.getsitepackages()[0])'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            site_packages = result.stdout.strip()
            # 确保 site-packages 在 sys.path 最前面
            if site_packages in sys.path:
                sys.path.remove(site_packages)
            sys.path.insert(0, site_packages)
    except Exception as e:
        print(f"[TEST] 调整 sys.path 失败: {e}")

import edge_tts

# 验证导入的版本
actual_version = edge_tts.__version__
module_file = getattr(edge_tts, '__file__', 'Unknown')
print(f"[TEST] 实际加载的 edge-tts 版本: {actual_version}")
print(f"[TEST] 模块路径: {module_file}")
```

### 4. 增强版本验证

在 update_progress_dialog.py 中添加版本验证：

```python
# 重新导入以验证
import edge_tts

# 显示导入的模块路径和版本
module_file = getattr(edge_tts, '__file__', 'Unknown')
actual_version = edge_tts.__version__
self.progress.emit(79, f"模块重载成功，实际版本: {actual_version}")

# 验证版本是否正确
if actual_version != latest_version:
    self.progress.emit(79, f"⚠️ [警告] 期望版本 {latest_version}，但实际加载了 {actual_version}")
    self.progress.emit(79, "💡 [建议] 可能需要重启程序以使用新版本")
```

## 修复的文件

1. **sp.py**
   - 修复 site-packages 路径获取
   - 修复 edge_tts_default 优先级

2. **videotrans/util/auto_dependency_updater.py**
   - 修复模块重载逻辑
   - 增强 sys.path 优先级调整
   - 添加版本验证

3. **videotrans/util/update_progress_dialog.py**
   - 增强模块重载诊断
   - 添加版本验证
   - 改进 sys.path 优先级调整

## 测试方法

### 1. 运行测试脚本
```bash
python test_edge_tts_reload_fix.py
```

### 2. 重新构建 EXE
```bash
python 完全自动构建脚本.py
```

### 3. 测试打包后的程序
1. 运行 `dist\VideoTrans主程序.exe`
2. 触发 Edge TTS 自动更新
3. 观察日志输出

### 预期结果

**修复前**：
```
[16:25:03] 模块重载成功，版本: 6.1.19
[16:25:03] ✅ [成功] 模块从系统 site-packages 加载
[16:25:03] 正在测试 edge-tts 7.2.7...
[16:25:04] 服务暂时不可用
```

**修复后**：
```
[16:25:03] 模块重载成功，实际版本: 7.2.7
[16:25:03] ✅ [成功] 模块从系统 site-packages 加载
[16:25:03] 正在测试 edge-tts 7.2.7...
[16:25:04] [TEST] 实际加载的 edge-tts 版本: 7.2.7
[16:25:04] [TEST] 模块路径: C:\...\site-packages\edge_tts\...
[16:25:05] ✅ 测试成功 (版本: 7.2.7)
```

## 关键改进

1. **正确的 sys.path 优先级**
   - 系统 site-packages > edge_tts_default
   - 确保新安装的版本能被正确加载

2. **彻底的模块重载**
   - 删除所有 edge_tts.* 子模块
   - 避免缓存的旧模块干扰

3. **实时版本验证**
   - 在测试前验证实际加载的版本
   - 提供清晰的诊断信息

4. **降级方案**
   - 如果获取系统 site-packages 失败
   - 仍然可以使用 edge_tts_default 作为后备

## 注意事项

1. **需要重新构建 EXE**
   - 修改了 sp.py，需要重新打包
   - 确保使用修复后的代码

2. **测试环境**
   - 在开发环境中测试正常
   - 在打包环境中测试自动更新

3. **版本兼容性**
   - 确保 edge-tts 7.2.7 可用
   - 如果服务不可用，等待一段时间后重试

## 总结

通过这次修复，我们解决了以下问题：

1. ✅ 修复了 sys.path 优先级问题
2. ✅ 修复了模块重载不彻底的问题
3. ✅ 修复了 edge_tts_default 优先级过高的问题
4. ✅ 增强了版本验证和诊断信息

现在，打包后的程序应该能够：
- 正确安装新版本的 edge-tts
- 正确加载新版本的 edge-tts
- 正确测试新版本的 edge-tts
- 提供清晰的诊断信息

如果测试仍然失败，可能是因为：
1. Edge TTS 服务本身不可用（需要等待）
2. 网络问题（检查网络连接）
3. 其他环境问题（查看详细日志）
