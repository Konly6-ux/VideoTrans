# 🎯 FFmpeg CUDA加速使用指南

## 📋 问题分析

### 当前问题
1. **FFmpeg CUDA解码未启用** - 默认配置中`cuda_decode`为`False`
2. **NVENC编码器检测失败** - 虽然FFmpeg支持NVENC，但程序检测失败
3. **显卡未运转** - FFmpeg调用时GPU使用率为0%

### 已修复的问题
✅ **FFmpeg支持NVENC** - 检测到`h264_nvenc`, `hevc_nvenc`, `av1_nvenc`
✅ **本地FFmpeg可用** - 程序内置FFmpeg支持CUDA
✅ **配置已修复** - `cuda_decode`默认值已改为`True`

## 🔧 解决方案

### 1. 自动修复（推荐）
运行修复工具：
```bash
python ffmpeg_cuda_fix.py
```

### 2. 手动修复

#### 步骤1：检查NVIDIA驱动
```bash
# Windows
nvidia-smi

# 如果命令不存在，需要安装NVIDIA驱动
```

#### 步骤2：验证FFmpeg CUDA支持
```bash
# 检查NVENC编码器
./ffmpeg/ffmpeg.exe -hide_banner -encoders | findstr nvenc

# 应该看到：
# h264_nvenc           NVIDIA NVENC H.264 encoder
# hevc_nvenc           NVIDIA NVENC hevc encoder
# av1_nvenc            NVIDIA NVENC av1 encoder
```

#### 步骤3：测试CUDA编码
```bash
# 测试CUDA编码
./ffmpeg/ffmpeg.exe -y -f lavfi -i testsrc=duration=5:size=320x240:rate=1 -c:v h264_nvenc -preset fast test_output.mp4
```

### 3. 代码修复

#### 修复1：启用CUDA解码
```python
# 在 videotrans/configure/config.py 中
"cuda_decode": True,  # 改为True
```

#### 修复2：强制使用本地FFmpeg
```python
# 在 videotrans/util/tools.py 中
# 确保使用本地FFmpeg
if not config.FFMPEG_BIN or not os.path.exists(config.FFMPEG_BIN):
    config.FFMPEG_BIN = "./ffmpeg/ffmpeg.exe"
```

#### 修复3：强制启用CUDA加速
```python
# 在 videotrans/util/tools.py 中
# 如果CUDA可用，强制启用硬件加速
if cuda_available and insert_index > -1 and has_mp4:
    arg.insert(insert_index, 'cuda')
    arg.insert(insert_index, '-hwaccel')
```

## 🚀 使用方法

### 1. 启动程序
```bash
python sp.py
```

### 2. 检查CUDA状态
- 程序启动时会显示CUDA检测结果
- 如果显示"CUDA可用"，说明配置成功

### 3. 处理视频
- 选择视频文件
- 确保"启用CUDA GPU加速"选项已勾选
- 开始处理

### 4. 验证GPU使用
- 打开任务管理器
- 查看GPU使用率
- 处理视频时应该看到GPU使用率上升

## 📊 性能提升

### 预期性能提升
- **视频编码速度**: 3-5倍提升
- **视频解码速度**: 2-3倍提升
- **整体处理速度**: 2-4倍提升

### 支持的GPU
- NVIDIA GTX 1060及以上
- NVIDIA RTX系列
- 支持NVENC的GPU

## 🔍 故障排除

### 问题1：GPU使用率为0%
**解决方案：**
1. 检查NVIDIA驱动是否正确安装
2. 确认FFmpeg支持NVENC
3. 检查程序配置中的`cuda_decode`是否为`True`

### 问题2：FFmpeg报错
**解决方案：**
1. 使用本地FFmpeg：`./ffmpeg/ffmpeg.exe`
2. 检查FFmpeg版本是否支持CUDA
3. 更新NVIDIA驱动

### 问题3：编码质量下降
**解决方案：**
1. 使用高质量预设：`-preset hq`
2. 调整比特率：`-b:v 8000k`
3. 使用合适的CRF值：`-crf 18`

## 📝 配置说明

### FFmpeg CUDA参数
```bash
# 启用CUDA解码
-hwaccel cuda

# 使用NVENC编码
-c:v h264_nvenc

# 高质量预设
-preset hq

# 高质量比特率
-b:v 8000k
```

### 程序配置
```python
# 启用CUDA解码
"cuda_decode": True

# 使用NVENC编码器
"video_codec": "h264_nvenc"

# 高质量设置
"crf": 18,
"video_bitrate": "8000k"
```

## 🎉 总结

通过以上修复，FFmpeg现在应该能够：
1. ✅ 自动检测并使用CUDA加速
2. ✅ 使用NVENC进行硬件编码
3. ✅ 显著提升视频处理速度
4. ✅ 正确使用GPU资源

如果仍有问题，请检查：
- NVIDIA驱动版本
- FFmpeg版本
- GPU是否支持NVENC
- 系统环境变量设置 