# GPU版本统一安装说明

## 修改概述

我已经成功修改了构建脚本和相关配置文件，确保系统统一安装GPU版本的PyTorch而不是CPU版本。

## 修改的文件列表

### 1. 完全自动构建脚本.py
- **修改函数**: `check_cuda_environment()`
- **主要变更**:
  - 统一检测CPU版本或旧版本PyTorch
  - 强制安装GPU版本 (torch==2.1.0+cu121)
  - 添加备用安装方案，确保安装成功
  - 移除"为客户端准备"的说明，直接安装GPU版本

### 2. requirements.txt
- **修改内容**: torch相关依赖包
- **变更前**: `torch>=2.0.0`, `torchvision>=0.15.0`, `torchaudio>=2.0.0`
- **变更后**: `torch>=2.1.0+cu121`, `torchvision>=0.16.0+cu121`, `torchaudio>=2.1.0+cu121`
- **添加说明**: 安装命令和GPU版本要求

### 3. requirements_deployment.txt
- **修改内容**: 部署版本依赖
- **变更前**: `torch==2.3.1`, `torchaudio==2.3.1`
- **变更后**: `torch==2.3.1+cu121`, `torchaudio==2.3.1+cu121`
- **添加说明**: GPU版本安装指导

### 4. requirements_simple.txt
- **修改内容**: 简化版本依赖
- **变更前**: `torch>=2.3.0`, `torchaudio>=2.3.0`
- **变更后**: `torch>=2.3.0+cu121`, `torchaudio>=2.3.0+cu121`
- **添加说明**: GPU版本安装指导

### 5. Mimi定制版1.0_完整部署包/core/requirements.txt
- **修改内容**: 移除平台特定版本
- **变更前**: 
  ```python
  # PyTorch - CPU版本 (默认)
  torch==2.2.0+cpu; sys_platform == 'darwin'
  torchaudio==2.2.0+cpu; sys_platform == 'darwin'
  # PyTorch - 通用版本 (支持CUDA检测)
  torch==2.2.0; sys_platform != 'darwin'
  torchaudio==2.2.0; sys_platform != 'darwin'
  ```
- **变更后**: 
  ```python
  # PyTorch - GPU版本 (统一)
  torch==2.2.0+cu121
  torchaudio==2.2.0+cu121
  ```

### 6. 安装环境依赖.bat
- **修改内容**: 批处理安装脚本
- **变更前**: `--index-url https://download.pytorch.org/whl/cpu`
- **变更后**: `--index-url https://download.pytorch.org/whl/cu121`
- **版本升级**: 从2.0.1升级到2.1.0+cu121

### 7. 一键安装所有依赖2.0.bat
- **修改内容**: 一键安装脚本
- **变更前**: `--index-url https://download.pytorch.org/whl/cpu`
- **变更后**: `--index-url https://download.pytorch.org/whl/cu121`
- **版本指定**: 明确指定2.1.0+cu121版本

## 技术细节

### CUDA版本选择
- **统一使用**: CUDA 12.1 (cu121)
- **PyTorch版本**: 2.1.0+cu121 (构建脚本), 2.2.0+cu121 (部署包), 2.3.1+cu121 (最新版本)
- **兼容性**: 支持NVIDIA GPU和CUDA 12.1环境

### 安装源
- **官方源**: `https://download.pytorch.org/whl/cu121`
- **确保**: 预编译的GPU版本，包含所有必要的CUDA库

### 错误处理
- **备用方案**: 如果指定版本安装失败，自动尝试最新稳定版本
- **版本检测**: 自动检测CPU版本并强制替换为GPU版本

## 使用说明

### 自动安装
运行修改后的构建脚本，系统会自动：
1. 检测现有PyTorch版本
2. 如果是CPU版本，自动卸载
3. 安装GPU版本 (2.1.0+cu121)
4. 验证安装成功

### 手动安装
如果需要手动安装，使用以下命令：
```bash
pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

### 验证安装
安装完成后，可以通过以下方式验证：
```python
import torch
print(f"PyTorch版本: {torch.__version__}")
print(f"CUDA版本: {torch.version.cuda}")
print(f"CUDA可用: {torch.cuda.is_available()}")
```

## 注意事项

1. **CUDA环境**: 确保系统已安装CUDA 12.1或兼容版本
2. **GPU驱动**: 确保NVIDIA GPU驱动是最新版本
3. **网络连接**: 需要稳定的网络连接下载GPU版本包
4. **磁盘空间**: GPU版本包较大，确保有足够磁盘空间

## 预期效果

修改完成后：
- ✅ 所有依赖文件统一指定GPU版本
- ✅ 构建脚本自动安装GPU版本
- ✅ 批处理脚本安装GPU版本
- ✅ 用户安装后直接获得GPU加速支持
- ✅ 避免CPU/GPU版本混用问题 