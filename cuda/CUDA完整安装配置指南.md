# CUDA完整安装配置指南

## 概述
本指南提供完整的CUDA环境安装和配置流程，确保VideoTrans能够正确使用GPU加速功能。

## 系统要求
- Windows 10/11 (64位)
- NVIDIA显卡 (支持CUDA)
- Python 3.8或更高版本
- 至少4GB显存 (推荐8GB以上)

## 第一步：检查系统兼容性

### 1.1 检查NVIDIA显卡
```cmd
nvidia-smi
```
如果显示显卡信息，说明已安装NVIDIA驱动。

### 1.2 检查CUDA支持
```cmd
nvidia-smi --query-gpu=compute_cap --format=csv
```
确保计算能力 >= 3.5

## 第二步：安装NVIDIA驱动

### 2.1 自动检测和安装
访问：https://www.nvidia.com/Download/index.aspx
选择您的显卡型号，下载并安装最新驱动。

### 2.2 验证安装
```cmd
nvidia-smi
```
应该显示显卡信息和驱动版本。

## 第三步：安装CUDA Toolkit

### 3.1 下载CUDA Toolkit
访问：https://developer.nvidia.com/cuda-downloads
选择：
- Operating System: Windows
- Architecture: x86_64
- Version: 11.8 或 12.1
- Installer Type: exe (local)

### 3.2 安装步骤
1. 运行下载的exe文件
2. 选择"自定义安装"
3. 确保选中以下组件：
   - CUDA
   - CUDA Development
   - Visual Studio Integration
4. 完成安装

### 3.3 验证CUDA安装
```cmd
nvcc --version
```
应该显示CUDA版本信息。

## 第四步：安装cuDNN

### 4.1 下载cuDNN
访问：https://developer.nvidia.com/cudnn
需要注册NVIDIA开发者账户。

### 4.2 安装步骤
1. 下载对应CUDA版本的cuDNN
2. 解压到CUDA安装目录
3. 将文件复制到相应位置

## 第五步：配置环境变量

### 5.1 系统环境变量
添加以下路径到PATH：
```
C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\bin
C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\libnvvp
C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\extras\CUPTI\lib64
```

### 5.2 验证环境变量
```cmd
echo %PATH%
```
确保包含CUDA路径。

## 第六步：安装PyTorch GPU版本

### 6.1 使用一键安装脚本
运行 `一键安装PyTorch_GPU.bat`

### 6.2 手动安装
```cmd
pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

### 6.3 验证PyTorch GPU支持
```python
import torch
print(f"PyTorch版本: {torch.__version__}")
print(f"CUDA可用: {torch.cuda.is_available()}")
print(f"GPU数量: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"GPU名称: {torch.cuda.get_device_name(0)}")
```

## 第七步：安装其他依赖

### 7.1 安装NumPy兼容版本
```cmd
pip install "numpy<2"
```

### 7.2 安装音频处理库
```cmd
pip install pydub
```

### 7.3 安装FFmpeg
确保FFmpeg在系统PATH中，或下载到项目目录。

## 第八步：验证完整安装

### 8.1 运行验证脚本
```cmd
python 验证CUDA安装.bat
```

### 8.2 测试GPU加速
```python
import torch
import time

# 创建测试张量
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
x = torch.randn(1000, 1000).to(device)
y = torch.randn(1000, 1000).to(device)

# 测试矩阵乘法
start_time = time.time()
z = torch.mm(x, y)
end_time = time.time()

print(f"GPU计算时间: {end_time - start_time:.4f}秒")
```

## 第九步：故障排除

### 9.1 常见问题

#### 问题1：CUDA不可用
**解决方案：**
- 检查NVIDIA驱动是否正确安装
- 确认显卡支持CUDA
- 验证CUDA Toolkit安装

#### 问题2：PyTorch无法识别GPU
**解决方案：**
- 重新安装PyTorch GPU版本
- 检查CUDA版本兼容性
- 验证环境变量设置

#### 问题3：内存不足
**解决方案：**
- 减少批处理大小
- 使用梯度检查点
- 升级显存

### 9.2 性能优化

#### 优化1：设置环境变量
```cmd
set CUDA_LAUNCH_BLOCKING=1
set CUDA_VISIBLE_DEVICES=0
```

#### 优化2：PyTorch优化
```python
torch.backends.cudnn.benchmark = True
torch.backends.cudnn.deterministic = False
```

## 第十步：完整环境修复

### 10.1 运行修复脚本
```cmd
python 完整环境修复.py
```

### 10.2 检查修复结果
脚本会自动：
- 修复NumPy兼容性问题
- 检查CUDA环境
- 修复FFmpeg路径
- 测试TTS功能
- 生成完整报告

## 总结

完成以上步骤后，您的系统应该具备：
- ✅ NVIDIA驱动
- ✅ CUDA Toolkit
- ✅ cuDNN
- ✅ PyTorch GPU版本
- ✅ 兼容的NumPy版本
- ✅ 音频处理库
- ✅ FFmpeg

现在可以享受GPU加速的VideoTrans功能了！

## 技术支持

如果遇到问题，请：
1. 检查系统日志
2. 运行诊断脚本
3. 查看错误报告
4. 联系技术支持

---

**注意：** 本指南适用于Windows系统，其他系统请参考相应的安装文档。 