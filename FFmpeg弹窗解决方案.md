# FFmpeg弹窗解决方案

## 🎯 问题描述

在构建后的版本中，程序在处理视频时会不断弹出FFmpeg的命令行窗口，导致用户体验不佳，出现闪屏现象。

## 🔧 解决方案

### 1. 创建全局FFmpeg管理器

创建了 `videotrans/util/ffmpeg_manager.py` 文件，实现了一个全局的FFmpeg管理器，具有以下特性：

- **自动检测构建版本**：通过 `sys._MEIPASS` 检测是否为PyInstaller打包的版本
- **禁止弹窗**：在Windows系统上使用 `subprocess.CREATE_NO_WINDOW` 标志
- **统一管理**：所有FFmpeg和FFprobe调用都通过管理器进行
- **路径自动检测**：自动查找FFmpeg可执行文件路径
- **错误处理**：完善的异常处理和日志记录

### 2. 核心功能

#### FFmpegManager类
```python
class FFmpegManager:
    def __init__(self):
        self._ffmpeg_path = None
        self._ffprobe_path = None
        self._is_built_version = self._detect_built_version()
        self._creation_flags = self._get_creation_flags()
        self._init_paths()
    
    def run_ffmpeg(self, cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
        # 使用CREATE_NO_WINDOW标志禁止弹窗
        # 自动处理路径和参数
    
    def run_ffprobe(self, cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
        # 同样禁止弹窗
```

#### 便捷函数
```python
def run_ffmpeg(cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
    return get_ffmpeg_manager().run_ffmpeg(cmd, **kwargs)

def run_ffprobe(cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
    return get_ffmpeg_manager().run_ffprobe(cmd, **kwargs)
```

### 3. 集成现有代码

#### 更新 `videotrans/task/_rate.py`
- 导入FFmpeg管理器：`from videotrans.util.ffmpeg_manager import run_ffmpeg, run_ffprobe`
- 更新 `run_ffmpeg_command` 函数，自动识别FFmpeg/FFprobe命令并使用管理器执行

#### 更新 `videotrans/util/tools.py`
- 导入FFmpeg管理器：`from videotrans.util.ffmpeg_manager import run_ffmpeg, run_ffprobe, get_ffmpeg_manager`
- 更新 `runffmpeg` 函数，使用管理器执行命令
- 更新 `runffprobe` 函数，使用管理器执行命令

#### 更新自动构建脚本
- 在 `完全自动构建脚本.py` 中添加FFmpeg管理器模块的隐藏导入：
  ```python
  "--hidden-import=videotrans.util.ffmpeg_manager",  # FFmpeg管理器模块
  ```

## ✅ 解决的问题

1. **禁止弹窗**：所有FFmpeg调用都不会再弹出命令行窗口
2. **统一管理**：所有FFmpeg相关操作都通过统一的管理器进行
3. **自动检测**：自动检测构建版本并应用相应的配置
4. **向后兼容**：保持与现有代码的完全兼容性
5. **错误处理**：提供完善的错误处理和日志记录

## 🧪 测试验证

创建了 `test_ffmpeg_manager.py` 测试脚本，验证：

- ✅ FFmpeg管理器初始化成功
- ✅ FFmpeg和FFprobe可用性检查
- ✅ 命令执行无弹窗
- ✅ 与现有代码集成正常
- ✅ 便捷函数工作正常

## 📋 修改的文件列表

1. **新增文件**：
   - `videotrans/util/ffmpeg_manager.py` - 全局FFmpeg管理器
   - `test_ffmpeg_manager.py` - 测试脚本
   - `FFmpeg弹窗解决方案.md` - 本文档

2. **修改文件**：
   - `videotrans/task/_rate.py` - 集成FFmpeg管理器
   - `videotrans/util/tools.py` - 集成FFmpeg管理器
   - `完全自动构建脚本.py` - 添加FFmpeg管理器模块导入

## 🚀 使用方法

### 开发环境
```python
from videotrans.util.ffmpeg_manager import run_ffmpeg, run_ffprobe

# 执行FFmpeg命令（无弹窗）
result = run_ffmpeg(['-i', 'input.mp4', '-c:v', 'libx264', 'output.mp4'])

# 执行FFprobe命令（无弹窗）
result = run_ffprobe(['-v', 'quiet', '-show_format', 'input.mp4'])
```

### 构建版本
在构建后的版本中，所有FFmpeg调用都会自动使用管理器，无需额外配置。

## 🎉 效果

- **用户体验提升**：不再有命令行窗口弹窗干扰
- **界面更清洁**：程序运行时界面保持稳定
- **功能完全保持**：所有FFmpeg功能正常工作
- **性能无影响**：管理器开销极小，不影响处理速度

## 📝 注意事项

1. **Windows专用**：`CREATE_NO_WINDOW` 标志仅在Windows系统上有效
2. **向后兼容**：所有现有代码无需修改即可享受无弹窗效果
3. **自动检测**：管理器会自动检测是否为构建版本并应用相应配置
4. **错误处理**：提供了完善的错误处理机制，确保程序稳定性

## 🔮 未来扩展

FFmpeg管理器设计为可扩展的架构，未来可以轻松添加：

- 更多FFmpeg工具支持（如ffplay）
- 更细粒度的配置选项
- 性能监控和统计
- 多线程支持优化

---

**总结**：通过创建全局FFmpeg管理器，完美解决了构建版本中FFmpeg命令行弹窗的问题，提升了用户体验，同时保持了所有功能的完整性和性能。 