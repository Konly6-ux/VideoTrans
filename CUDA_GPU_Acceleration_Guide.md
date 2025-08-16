# VideoTrans CUDA GPU加速配置指南

## 🎯 概述

VideoTrans主程序已移除GPU版本的PyTorch打包，以减小程序体积。用户需要单独配置CUDA环境来启用GPU加速功能。

## 🚀 启用GPU加速的步骤

### 1. 系统要求
- Windows 10/11 (64位)
- NVIDIA GPU (支持CUDA 12.1)
- 至少 4GB GPU显存
- 已安装NVIDIA驱动

### 2. 安装CUDA Toolkit
1. 下载并安装 [CUDA Toolkit 12.1](https://developer.nvidia.com/cuda-12-1-0-download-archive)
2. 选择Windows版本，按照安装向导完成安装
3. 安装完成后重启系统

### 3. 安装GPU版本的PyTorch
```bash
# 卸载现有CPU版本（如果有）
pip uninstall torch torchvision torchaudio

# 安装CUDA 12.1版本的PyTorch
pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

### 4. 验证安装
```python
import torch
print(f"PyTorch版本: {torch.__version__}")
print(f"CUDA可用: {torch.cuda.is_available()}")
print(f"CUDA版本: {torch.version.cuda}")
if torch.cuda.is_available():
    print(f"GPU数量: {torch.cuda.device_count()}")
    print(f"当前GPU: {torch.cuda.get_device_name(0)}")
```

## 🎮 UI界面GPU加速按钮

### 功能说明
- **🚀 GPU加速 [OFF]**: 默认状态，使用CPU模式
- **🚀 GPU加速 [ON]**: 启用状态，使用GPU加速

### 使用方法
1. 启动VideoTrans主程序
2. 在"开始处理"按钮旁边找到"🚀 GPU加速"按钮
3. 点击按钮切换GPU加速状态
4. 启用后按钮变为绿色，显示"[ON]"
5. 禁用后按钮变为紫色，显示"[OFF]"

### 状态指示
- **紫色按钮**: GPU加速已禁用，使用CPU模式
- **绿色按钮**: GPU加速已启用，使用GPU模式

## 🔧 自动配置脚本

### 使用依赖安装脚本
```bash
python install_dependencies.py
```

### 手动安装命令
```bash
# 核心依赖
pip install PySide6>=6.5.0 PyQt5>=5.15.0 requests>=2.28.0 pymysql>=1.0.0

# AI模型依赖
pip install edge-tts>=6.1.0 pydub>=0.25.0 whisper>=1.0.0 faster-whisper>=0.9.0
pip install openai>=1.0.0 transformers>=4.30.0 tokenizers>=0.13.0
pip install librosa>=0.10.0 soundfile>=0.12.0 scipy>=1.10.0 numpy==1.26.4

# PyTorch GPU版本
pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

## 📊 性能对比

### CPU模式
- 处理速度: 较慢
- 内存使用: 较低
- 兼容性: 最高
- 适用场景: 开发测试、低配置设备

### GPU模式
- 处理速度: 快5-10倍
- 内存使用: 较高
- 兼容性: 需要CUDA环境
- 适用场景: 生产环境、批量处理

## 🚨 常见问题

### Q: 程序提示"CUDA不可用"
**A**: 检查以下几点：
1. NVIDIA驱动是否正确安装
2. CUDA Toolkit是否正确安装
3. PyTorch是否为GPU版本
4. 系统环境变量是否正确设置

### Q: GPU加速按钮点击无反应
**A**: 检查以下几点：
1. PyTorch是否正确安装
2. 是否有Python错误日志
3. 程序是否正常运行

### Q: 启用GPU加速后程序崩溃
**A**: 可能原因：
1. GPU显存不足
2. CUDA版本不兼容
3. PyTorch版本问题

### Q: 如何强制使用CPU模式
**A**: 方法：
1. 点击GPU加速按钮，确保显示"[OFF]"
2. 或者在代码中设置 `force_cpu = True`

## 💡 优化建议

### 1. 显存优化
- 使用较小的模型（tiny, base, small）
- 减少批处理大小
- 及时清理GPU缓存

### 2. 性能优化
- 启用半精度计算（float16）
- 使用GPU内存池
- 并行处理多个任务

### 3. 稳定性优化
- 定期更新NVIDIA驱动
- 使用稳定版本的PyTorch
- 监控GPU温度和显存使用

## 🔍 故障排除

### 检查CUDA环境
```bash
# 检查NVIDIA驱动
nvidia-smi

# 检查CUDA版本
nvcc --version

# 检查PyTorch
python -c "import torch; print(torch.cuda.is_available())"
```

### 重新安装PyTorch
```bash
# 完全卸载
pip uninstall torch torchvision torchaudio

# 清理缓存
pip cache purge

# 重新安装
pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121 --no-cache-dir
```

## 📞 技术支持

如果遇到问题，请：
1. 检查错误日志
2. 确认系统环境
3. 提供详细的错误信息
4. 联系技术支持

---

**注意**: 本指南适用于VideoTrans主程序。管理工具不需要GPU加速功能。 