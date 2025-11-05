# VideoTrans 分发说明

## 文件结构

打包后的程序需要以下文件结构：

```
VideoTrans/
├── VideoTrans主程序.exe          # 主程序
├── models/                        # AI模型文件夹（必需）
│   └── models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/
│       └── snapshots/
│           └── .../
│               ├── model.bin      # 主模型文件（1.5GB）
│               ├── config.json
│               ├── tokenizer.json
│               └── ...
├── ffmpeg/                        # FFmpeg工具（已打包）
└── ...其他文件
```

## 为什么models文件夹不打包？

1. **文件太大**：models文件夹约1.6GB，打包到exe会导致：
   - exe文件过大（>2GB）
   - 构建时间过长（>30分钟）
   - 可能触发PyInstaller的限制
   - 启动速度变慢

2. **更新方便**：
   - 模型文件可以单独更新
   - 不需要重新打包整个程序
   - 用户可以选择不同的模型

3. **灵活性**：
   - 用户可以使用自己的模型
   - 可以添加更多模型
   - 节省磁盘空间（不重复存储）

## 分发方法

### 方法1：压缩包分发（推荐）

1. 创建文件夹结构：
   ```
   VideoTrans/
   ├── VideoTrans主程序.exe
   └── models/
       └── (模型文件)
   ```

2. 压缩为zip文件：
   ```
   VideoTrans_v1.0.zip
   ```

3. 用户解压后直接运行exe

### 方法2：安装程序

1. 使用NSIS或Inno Setup创建安装程序
2. 安装时复制models文件夹
3. 创建桌面快捷方式

### 方法3：分离下载

1. 主程序单独分发（小文件）
2. models文件夹单独下载（大文件）
3. 首次运行时提示下载模型

## 用户使用说明

1. 解压VideoTrans压缩包
2. 确保models文件夹与exe在同一目录
3. 双击VideoTrans主程序.exe运行

## 故障排除

### 问题：提示找不到models文件夹

**解决方法：**
1. 检查models文件夹是否存在
2. 确保models文件夹与exe在同一目录
3. 检查models文件夹是否包含模型文件

### 问题：模型加载失败

**解决方法：**
1. 检查model.bin文件是否完整（约1.5GB）
2. 重新下载模型文件
3. 检查文件权限

## 开发者注意事项

1. **构建时**：models文件夹不会被打包
2. **测试时**：确保models文件夹在正确位置
3. **分发时**：记得包含models文件夹
4. **更新时**：可以只更新exe，不更新models

## 模型文件下载

如果需要重新下载模型文件：

```bash
# 使用huggingface-cli下载
huggingface-cli download mobiuslabsgmbh/faster-whisper-large-v3-turbo --local-dir models
```

或访问：
https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo
