# Edge TTS 启动检测逻辑替换完成报告

## 问题分析

### 用户反馈
用户在点击"开始处理"后，程序会自动检测 Edge TTS 版本，但这个旧的检测逻辑：
1. 会尝试多个版本（6.1.19, 7.2.7, 7.2.6, 7.2.5, 6.1.18）
2. 所有版本都返回 403 错误
3. 最终显示"未找到可用版本"
4. **没有弹出自动修复对话框**

### 根本原因
程序在启动时使用的是 `edge_tts_version_manager.py` 中的旧逻辑：
- 位置：`sp.py` 第 12159 行
- 函数：`ensure_edge_tts_available()`
- 问题：这个旧逻辑只会尝试安装不同版本，但不会触发新的带 GUI 的自动修复系统

## 解决方案

### 已完成的修改

#### 1. 替换启动检测逻辑
**文件：** `sp.py` 第 12158-12169 行

**旧代码：**
```python
# 3. 检查 Edge TTS 版本（自动修复）
try:
    from videotrans.tts.edge_tts_version_manager import ensure_edge_tts_available
    self.log("[SEARCH] 检查 Edge TTS 版本...")
    edge_ok, edge_result = ensure_edge_tts_available()
    if edge_ok:
        self.log(f"[OK] Edge TTS 版本 {edge_result} 可用")
    else:
        self.log(f"[WARN] Edge TTS 检查失败: {edge_result}")
        warnings.append(f"Edge TTS: {edge_result}")
except Exception as e:
    self.log(f"[WARN] Edge TTS 版本检查跳过: {e}")
```

**新代码：**
```python
# 3. 检查 Edge TTS 版本（使用新的自动修复系统）
try:
    self.log("[SEARCH] 检查 Edge TTS 可用性...")
    
    # 先快速测试当前版本是否可用
    import asyncio
    import edge_tts
    import tempfile
    import os
    
    async def quick_test():
        try:
            communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                temp_file = f.name
            try:
                await asyncio.wait_for(communicate.save(temp_file), timeout=10)
                if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                    return True
            finally:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
        except Exception as e:
            error_msg = str(e).lower()
            # 检测 403 错误
            if "403" in error_msg:
                return False
        return False
    
    edge_ok = asyncio.run(quick_test())
    
    if edge_ok:
        self.log(f"[OK] Edge TTS 当前版本可用")
    else:
        self.log("[WARN] Edge TTS 服务不可用，启动自动修复...")
        
        # 使用新的带 GUI 的自动修复系统
        try:
            from videotrans.util.update_progress_dialog import show_update_progress_dialog
            
            self.log("[AUTO_FIX] 显示自动修复进度对话框...")
            fix_success, fix_message = show_update_progress_dialog()
            
            if fix_success:
                self.log(f"[OK] Edge TTS 自动修复成功: {fix_message}")
                self.log("[INFO] 请重新启动程序以应用更新")
                warnings.append("Edge TTS 已修复，请重启程序")
            else:
                self.log(f"[WARN] Edge TTS 自动修复失败: {fix_message}")
                warnings.append(f"Edge TTS 修复失败: {fix_message}")
        
        except ImportError:
            # 降级到命令行模式
            self.log("[AUTO_FIX] GUI 不可用，使用命令行模式...")
            try:
                from videotrans.util.auto_dependency_updater import auto_fix_dependencies
                fix_success, fix_message = auto_fix_dependencies()
                
                if fix_success:
                    self.log(f"[OK] Edge TTS 自动修复成功: {fix_message}")
                    warnings.append("Edge TTS 已修复，请重启程序")
                else:
                    self.log(f"[WARN] Edge TTS 自动修复失败: {fix_message}")
                    warnings.append(f"Edge TTS: {fix_message}")
            except Exception as e:
                self.log(f"[ERROR] 自动修复失败: {e}")
                warnings.append("Edge TTS 不可用，请手动修复")

except Exception as e:
    self.log(f"[WARN] Edge TTS 检查跳过: {e}")
```

### 新逻辑的优势

#### 1. 快速检测
- 只测试当前版本是否可用（10秒超时）
- 不会尝试多个版本（避免浪费时间）
- 立即检测 403 错误

#### 2. 智能修复
- 检测到 403 错误后，立即弹出 GUI 进度对话框
- 显示实时更新进度
- 用户体验更好

#### 3. 降级方案
- 如果 GUI 不可用，自动切换到命令行模式
- 确保在任何环境下都能修复

#### 4. 用户提示
- 修复成功后提示用户重启程序
- 修复失败时给出明确的错误信息

## 完整的自动修复流程

### 用户操作流程
1. 用户点击"开始处理"按钮
2. 程序自动检测 Edge TTS 可用性
3. 如果检测到 403 错误：
   - 弹出进度对话框
   - 显示"正在修复 Edge TTS..."
   - 实时显示更新进度
4. 修复完成后：
   - 提示用户重启程序
   - 用户重启后即可正常使用

### 技术流程
```
开始处理
    ↓
快速测试 Edge TTS (10秒)
    ↓
检测到 403 错误？
    ↓ 是
显示 GUI 进度对话框
    ↓
调用 auto_fix_dependencies()
    ↓
下载并安装最新版本
    ↓
修复成功？
    ↓ 是
提示用户重启程序
    ↓
用户重启
    ↓
正常使用
```

## 已集成的自动修复点

现在程序在以下 3 个位置都集成了自动修复：

### 1. 启动时检测（新增）
- **位置：** `sp.py` 第 12158 行
- **触发时机：** 用户点击"开始处理"按钮
- **特点：** 主动检测，快速响应

### 2. 配音阶段错误处理
- **位置：** `videotrans/tts/_edgetts.py` 第 413 行
- **触发时机：** 配音过程中遇到 403 错误
- **特点：** 被动触发，错误恢复

### 3. 配音阶段错误处理（优化版）
- **位置：** `videotrans/tts/_edgetts_optimized.py` 第 292 行
- **触发时机：** 配音过程中遇到 403 错误
- **特点：** 被动触发，错误恢复

## 测试验证

### 测试步骤
1. ✅ 回退到 edge-tts 6.1.19（已失效版本）
2. ⏳ 点击"开始处理"按钮
3. ⏳ 观察是否弹出自动修复对话框
4. ⏳ 验证是否成功更新到最新版本
5. ⏳ 重启程序后测试是否正常工作

### 预期结果
```
[SEARCH] 检查 Edge TTS 可用性...
[WARN] Edge TTS 服务不可用，启动自动修复...
[AUTO_FIX] 显示自动修复进度对话框...
[进度对话框弹出]
  正在修复 Edge TTS...
  ▓▓▓▓▓▓▓▓▓▓ 100%
  修复完成！
[OK] Edge TTS 自动修复成功: 已更新到 edge-tts 7.2.7
[INFO] 请重新启动程序以应用更新
```

## 文件修改清单

### 核心文件
- ✅ `sp.py` - 替换启动检测逻辑
- ✅ `videotrans/tts/_edgetts.py` - 配音阶段自动修复
- ✅ `videotrans/tts/_edgetts_optimized.py` - 配音阶段自动修复（优化版）
- ✅ `videotrans/util/auto_dependency_updater.py` - 核心自动更新器
- ✅ `videotrans/util/update_progress_dialog.py` - GUI 进度对话框

### 构建配置
- ✅ `完全自动构建脚本.py` - 已包含所有必要的 hidden imports

## 下一步操作

### 立即执行
1. ⏳ 测试启动检测逻辑
2. ⏳ 验证自动修复对话框是否弹出
3. ⏳ 重新构建程序
4. ⏳ 测试打包后的 exe 文件

### 测试命令
```bash
# 1. 回退到旧版本
python -m pip install edge-tts==6.1.19 -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 启动主程序
python sp.py

# 3. 点击"开始处理"按钮，观察是否弹出自动修复对话框
```

## 总结

### 问题
旧的启动检测逻辑会尝试多个版本但不会弹出自动修复对话框。

### 解决方案
用新的带 GUI 进度条的自动修复系统替换旧逻辑。

### 优势
1. 快速检测（10秒内完成）
2. 智能修复（自动弹出 GUI 对话框）
3. 用户友好（实时显示进度）
4. 多重保障（3 个自动修复点）

### 状态
- ✅ 代码修改完成
- ⏳ 等待测试验证
- ⏳ 等待重新构建

---

**报告生成时间：** 2026-01-25  
**修改状态：** 已完成，等待测试
