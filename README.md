# VideoTrans - 视频翻译配音工具

![VideoTrans Logo](videotrans/styles/logo.png)

## 📖 项目简介

VideoTrans 是一个强大的视频翻译配音工具，支持多种语言的视频内容自动翻译和配音。本项目基于 AI 技术，提供了从语音识别、文本翻译到语音合成的完整解决方案。

### ✨ 主要特性

- 🎙️ **多模型语音识别**：支持 Faster-Whisper、OpenAI-Whisper、FunASR 等多种识别引擎
- 🌐 **多语言翻译**：支持中文、英语、日语、韩语、法语、德语等多种语言互译
- 🔊 **高质量配音**：集成 Edge-TTS、CosyVoice、ChatTTS 等多种 TTS 引擎
- ⚡ **本地模型优先**：自动检测并优先使用本地已下载的模型，避免重复下载
- 🎯 **智能处理**：支持智能调速、音频对齐、保留气口等高级功能
- 🖥️ **简洁界面**：现代化 GUI 界面，操作简单直观

## 🚀 快速开始

### 环境要求

- Python 3.8+
- PySide6
- FFmpeg

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/YOUR_USERNAME/VideoTrans.git
cd VideoTrans
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **安装FFmpeg**
   - **Windows**: 下载 FFmpeg 并添加到系统 PATH
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg`

4. **运行程序**
```bash
python sp.py
```

## 📁 重要文件说明

**⚠️ 注意：以下大文件夹不会上传到GitHub仓库中**

### 不包含在仓库中的文件夹：

- **`models/` (约9GB)** - AI模型文件
  - 包含 Whisper 语音识别模型
  - 需要首次运行时自动下载
  - 或手动下载放置到此目录

- **`venv/` (约3GB)** - Python虚拟环境
  - 需要本地创建：`python -m venv venv`
  - 激活环境后安装依赖

- **`logs/` (动态大小)** - 运行日志
  - 程序运行时自动生成
  - 用于调试和错误排查

### 首次运行设置：

1. **创建必需目录**
```bash
mkdir -p models logs tmp
```

2. **创建虚拟环境**（推荐）
```bash
python -m venv venv
# macOS/Linux
source venv/bin/activate
# Windows
venv\Scripts\activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **模型自动下载**
   - 首次使用语音识别时，程序会自动下载对应模型
   - 推荐使用 `large-v3-turbo` 模型（速度快，精度高）
   - 模型文件较大（1-3GB），请确保网络稳定

### 为什么不上传这些文件？

- **GitHub文件大小限制**：单个文件不能超过100MB，仓库总大小建议不超过1GB
- **用户自定义**：不同用户可能需要不同的模型和环境配置
- **下载效率**：这些大文件通过专门渠道下载更快更稳定
- **版本控制**：避免大文件影响git操作性能

## 📋 使用说明

### 基本使用流程

1. **启动程序**
   ```bash
   python sp.py
   ```

2. **选择文件**
   - 点击"选择视频"按钮选择要处理的视频文件
   - 点击"选择目录"按钮选择输出目录

3. **配置模型**
   - **语音识别**：选择识别引擎和具体模型
     - 推荐使用 `Faster-Whisper(本地)` + `large-v3-turbo`（速度最快）
   - **翻译模型**：选择翻译服务
   - **配音模型**：选择TTS引擎和语音角色

4. **语言设置**
   - 选择源语言（支持自动检测）
   - 选择目标语言
   - 选择配音角色

5. **高级设置**（可选）
   - ✅ 保留自然气口：保持语音的自然停顿
   - ✅ 启用智能调速：自动调整语音速度匹配视频
   - ✅ AI自动对齐：精确对齐音频和字幕时间
   - ✅ 仅保存视频文件：只输出最终视频，不保留中间文件
   - ✅ 清理缓存文件：处理完成后自动清理临时文件

6. **开始处理**
   - 点击"🚀 开始处理"按钮
   - 在处理日志中查看实时进度
   - 点击进度条可以打开输出文件夹

### 模型推荐

#### 语音识别模型
- **精度优先**: `Faster-Whisper(本地)` + `large-v3`
- **速度优先**: `Faster-Whisper(本地)` + `large-v3-turbo` ⭐推荐
- **平衡选择**: `Faster-Whisper(本地)` + `medium`

#### 翻译模型
- **免费选择**: Google翻译、微软翻译、MyMemory API
- **本地部署**: OTT翻译、LibreTranslate

#### 配音模型
- **推荐**: Edge-TTS（免费，质量高，多语言支持）
- **本地**: CosyVoice、ChatTTS、FishTTS

## 🔧 配置说明

### 本地模型管理

程序会自动检测 `models/` 目录下的本地模型：

```
models/
├── tiny.pt                    # OpenAI Whisper 格式
├── large-v3.pt               # OpenAI Whisper 格式
├── models--Systran--faster-whisper-large-v3/    # Faster-Whisper 格式
└── models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/
```

### 参数配置

编辑 `params.json.example` 并重命名为 `params.json` 进行高级配置。

## 🐛 常见问题

### Q: 程序提示模型重复下载
**A**: 程序已优化本地模型检测，会优先使用已下载的模型。确保使用 `Faster-Whisper(本地)` 模式。

### Q: large-v3-turbo 模型找不到
**A**: 确保模型文件存在于 `models/` 目录，程序会自动检测并在界面中显示。

### Q: 处理速度慢
**A**: 
- 使用 `large-v3-turbo` 模型（比 large-v3 快30%）
- 启用本地模型而非在线API
- 根据硬件配置选择合适的模型大小

### Q: 音视频不同步
**A**: 启用"智能调速"和"AI自动对齐"功能，程序会自动处理同步问题。

## 📁 项目结构

```
VideoTrans/
├── sp.py                     # 主启动文件
├── api.py                    # API接口
├── cli.py                    # 命令行接口
├── requirements.txt          # 依赖包列表
├── videotrans/              # 核心模块
│   ├── gui/                 # GUI界面
│   │   └── enhanced_main.py # 增强版主界面
│   ├── recognition/         # 语音识别模块
│   ├── translator/          # 翻译模块
│   ├── tts/                # 语音合成模块
│   ├── configure/           # 配置管理
│   ├── task/               # 任务处理
│   └── util/               # 工具函数
├── models/                  # 模型文件目录
├── logs/                    # 日志文件
└── docs/                    # 文档目录
```

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 语音识别
- [Faster-Whisper](https://github.com/guillaumekln/faster-whisper) - 优化的Whisper实现
- [Edge-TTS](https://github.com/rany2/edge-tts) - 微软语音合成
- [PySide6](https://doc.qt.io/qtforpython/) - GUI框架

## 📞 支持

如果您遇到问题或有建议，请：
- 提交 [Issue](https://github.com/YOUR_USERNAME/VideoTrans/issues)
- 查看 [文档](docs/)
- 联系维护者

---

⭐ 如果这个项目对您有帮助，请给个星标支持！
