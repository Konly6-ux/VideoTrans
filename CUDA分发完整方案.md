# CUDA GPU加速分发完整方案

## 目录
1. [概述](#概述)
2. [用户需要什么](#用户需要什么)
3. [分发方案](#分发方案)
4. [自动检测和安装](#自动检测和安装)
5. [用户指南](#用户指南)
6. [故障排除](#故障排除)

---

## 概述

### 什么是CUDA加速？

CUDA是NVIDIA的并行计算平台，可以让程序使用GPU进行加速：
- **视频处理速度**: 提升3-10倍
- **语音识别速度**: 提升5-20倍
- **视频编码速度**: 提升5-15倍

### 用户需要什么硬件？

**必需条件**:
- NVIDIA显卡（GTX 10系列及以上，推荐RTX系列）
- 至少4GB显存（推荐6GB以上）
- Windows 10/11 64位系统

**支持的显卡**:
- ✓ RTX 40系列（4090, 4080, 4070等）
- ✓ RTX 30系列（3090, 3080, 3070, 3060等）
- ✓ RTX 20系列（2080, 2070, 2060等）
- ✓ GTX 16系列（1660, 1650等）
- ✓ GTX 10系列（1080, 1070, 1060等）

---

## 用户需要什么

### 方案A: 最简单（推荐给普通用户）

**只需要安装NVIDIA驱动**

用户只需要：
1. 安装最新的NVIDIA显卡驱动
2. 运行你的程序
3. 程序自动检测并使用GPU

**优点**:
- 用户操作最简单
- 不需要额外安装
- 程序自动处理一切

**缺点**:
- 首次运行时会自动下载CUDA组件（约2GB）
- 需要网络连接

### 方案B: 完整离线包（推荐给企业用户）

**提供完整的离线安装包**

包含：
1. 你的程序
2. CUDA Runtime（预装）
3. cuDNN库（预装）
4. 所有依赖

**优点**:
- 完全离线可用
- 安装即用
- 不需要网络

**缺点**:
- 安装包较大（约3-5GB）
- 需要为不同CUDA版本提供不同包

### 方案C: 混合方案（最佳平衡）

**提供基础包 + 自动下载**

1. 基础程序包（不含CUDA）
2. 首次运行时检测GPU
3. 如果有GPU，提示用户下载CUDA组件
4. 自动下载并安装

**优点**:
- 基础包小（约500MB）
- 有GPU的用户自动获得加速
- 无GPU的用户也能正常使用

**缺点**:
- 首次需要网络连接

---

## 分发方案

### 推荐方案：混合方案实施

#### 1. 程序结构

```
你的程序/
├── 主程序.exe
├── ffmpeg/
│   ├── ffmpeg.exe
│   └── ffprobe.exe
├── models/
│   └── (AI模型)
├── cuda_installer/
│   ├── check_cuda.bat
│   ├── install_cuda.bat
│   └── cuda_components.json
└── README.txt
```

#### 2. CUDA组件清单

**必需组件**:
- CUDA Runtime 12.1 或 11.8
- cuDNN 8.9
- PyTorch with CUDA support

**可选组件**:
- CUDA Toolkit（开发用，用户不需要）

#### 3. 自动检测脚本

创建 `check_cuda.bat`:
```batch
@echo off
echo 检测NVIDIA GPU...

nvidia-smi >nul 2>&1
if %errorlevel% equ 0 (
    echo [✓] 检测到NVIDIA GPU
    echo [信息] 您的系统支持GPU加速
    echo.
    echo 是否下载CUDA加速组件？（约2GB）
    echo 这将显著提升处理速度（3-10倍）
    echo.
    set /p choice="下载CUDA组件? (Y/N): "
    if /i "%choice%"=="Y" goto install
    if /i "%choice%"=="y" goto install
    echo [跳过] 将使用CPU模式运行
    goto end
) else (
    echo [信息] 未检测到NVIDIA GPU
    echo [信息] 程序将使用CPU模式运行
    goto end
)

:install
echo [下载] 正在下载CUDA组件...
call install_cuda.bat
goto end

:end
pause
```

#### 4. 自动安装脚本

创建 `install_cuda.bat`:
```batch
@echo off
echo ========================================
echo    CUDA加速组件自动安装
echo ========================================
echo.

:: 检查Python环境
if not exist ".venv\Scripts\python.exe" (
    echo [错误] Python环境未找到
    pause
    exit /b 1
)

:: 安装PyTorch with CUDA
echo [1/3] 安装 PyTorch (CUDA 12.1)...
.venv\Scripts\pip.exe install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

if %errorlevel% neq 0 (
    echo [!] PyTorch安装失败，尝试CUDA 11.8版本...
    .venv\Scripts\pip.exe install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
)

:: 安装faster-whisper with CUDA
echo [2/3] 安装 Faster-Whisper (CUDA)...
.venv\Scripts\pip.exe install faster-whisper

:: 验证CUDA
echo [3/3] 验证CUDA安装...
.venv\Scripts\python.exe -c "import torch; print(f'CUDA可用: {torch.cuda.is_available()}'); print(f'CUDA版本: {torch.version.cuda}'); print(f'GPU数量: {torch.cuda.device_count()}'); print(f'GPU名称: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"无\"}')"

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo CUDA加速组件安装成功！
    echo ========================================
    echo.
    echo 程序现在将使用GPU加速
    echo 视频处理速度将提升3-10倍
) else (
    echo.
    echo [!] CUDA验证失败
    echo [信息] 程序将使用CPU模式
)

echo.
pause
```

---

## 自动检测和安装

### 在程序中集成自动检测

在你的主程序 `sp.py` 中添加：

```python
def check_and_setup_cuda():
    """检查并设置CUDA环境"""
    try:
        import torch
        
        if torch.cuda.is_available():
            print(f"[✓] CUDA可用: {torch.cuda.get_device_name(0)}")
            print(f"[✓] CUDA版本: {torch.version.cuda}")
            return True
        else:
            print("[!] CUDA不可用，将使用CPU模式")
            
            # 检查是否有NVIDIA GPU
            try:
                import subprocess
                result = subprocess.run(
                    ['nvidia-smi'],
                    capture_output=True,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                
                if result.returncode == 0:
                    # 有GPU但CUDA不可用
                    print("[提示] 检测到NVIDIA GPU，但CUDA未正确配置")
                    print("[建议] 运行 install_cuda.bat 安装CUDA组件")
                    
                    # 询问用户是否安装
                    response = QMessageBox.question(
                        None,
                        "GPU加速",
                        "检测到NVIDIA GPU，是否安装CUDA加速组件？\n"
                        "这将显著提升处理速度（3-10倍）\n"
                        "需要下载约2GB数据",
                        QMessageBox.Yes | QMessageBox.No
                    )
                    
                    if response == QMessageBox.Yes:
                        # 运行安装脚本
                        subprocess.Popen(['install_cuda.bat'])
                        QMessageBox.information(
                            None,
                            "安装中",
                            "CUDA组件正在后台安装\n"
                            "安装完成后请重启程序"
                        )
                        return False
                        
            except Exception:
                pass
            
            return False
            
    except ImportError:
        print("[!] PyTorch未安装，将使用CPU模式")
        return False

# 在程序启动时调用
cuda_available = check_and_setup_cuda()
```

---

## 用户指南

### 给用户的README.txt

```
========================================
GPU加速使用指南
========================================

本程序支持NVIDIA GPU加速，可显著提升处理速度。

【系统要求】
- NVIDIA显卡（GTX 10系列及以上）
- 最新的NVIDIA驱动程序
- Windows 10/11 64位

【首次使用】
1. 确保已安装最新的NVIDIA驱动
   下载地址: https://www.nvidia.com/drivers

2. 运行程序，系统会自动检测GPU

3. 如果检测到GPU，会提示安装CUDA组件
   - 选择"是"：自动下载安装（约2GB）
   - 选择"否"：使用CPU模式

【手动安装CUDA】
如果自动安装失败，可以手动安装：
1. 运行 install_cuda.bat
2. 等待安装完成
3. 重启程序

【验证GPU加速】
程序启动时会显示：
- [✓] CUDA可用: NVIDIA GeForce RTX 3060
- [✓] CUDA版本: 12.1

如果看到这些信息，说明GPU加速已启用。

【性能对比】
CPU模式: 处理10分钟视频需要约30分钟
GPU模式: 处理10分钟视频需要约5分钟

【故障排除】
1. 如果GPU加速不工作：
   - 更新NVIDIA驱动到最新版本
   - 运行 check_cuda.bat 检查状态
   - 重新运行 install_cuda.bat

2. 如果出现内存不足错误：
   - 关闭其他占用GPU的程序
   - 降低视频分辨率
   - 使用CPU模式

【技术支持】
如有问题，请查看 故障排除.md
或联系技术支持
```

---

## 故障排除

### 常见问题和解决方案

#### 问题1: CUDA不可用

**症状**: 程序显示"CUDA不可用"

**解决方案**:
1. 检查NVIDIA驱动
   ```batch
   nvidia-smi
   ```
   
2. 重新安装CUDA组件
   ```batch
   install_cuda.bat
   ```

3. 验证PyTorch
   ```python
   python -c "import torch; print(torch.cuda.is_available())"
   ```

#### 问题2: GPU内存不足

**症状**: 程序崩溃或报错"CUDA out of memory"

**解决方案**:
1. 关闭其他GPU程序
2. 降低批处理大小
3. 使用CPU模式

#### 问题3: 驱动版本过旧

**症状**: CUDA初始化失败

**解决方案**:
1. 更新NVIDIA驱动到最新版本
2. 确保驱动版本 >= 522.06（CUDA 12.1）
3. 或使用CUDA 11.8（驱动 >= 450.80.02）

---

## 分发清单

### 给用户的完整包

```
程序安装包/
├── 主程序.exe
├── README.txt (用户指南)
├── 故障排除.md
├── check_cuda.bat (检测脚本)
├── install_cuda.bat (安装脚本)
├── ffmpeg/
│   ├── ffmpeg.exe
│   └── ffprobe.exe
├── models/
│   └── (预装的AI模型)
└── .venv/
    └── (Python环境，不含CUDA)
```

### 可选：完整离线包

```
程序完整包_GPU版/
├── 主程序.exe
├── README.txt
├── ffmpeg/
├── models/
└── .venv/
    └── (包含CUDA的完整Python环境)
```

---

## 最佳实践

### 1. 提供两个版本

- **标准版**（500MB）: 不含CUDA，首次运行时下载
- **完整版**（3GB）: 包含CUDA，开箱即用

### 2. 智能检测

程序启动时自动：
1. 检测GPU
2. 检测CUDA
3. 提示用户安装（如果需要）
4. 自动回退到CPU（如果GPU不可用）

### 3. 用户友好

- 清晰的提示信息
- 进度显示
- 错误处理
- 自动重试

### 4. 性能监控

在程序中显示：
- 当前使用的设备（GPU/CPU）
- 处理速度
- GPU利用率

---

## 总结

### 推荐方案

**对于大多数用户**:
1. 分发标准版（不含CUDA）
2. 程序自动检测GPU
3. 提示用户安装CUDA组件
4. 自动下载安装
5. GPU不可用时自动使用CPU

**对于企业用户**:
1. 提供完整离线包
2. 包含所有CUDA组件
3. 安装即用

### 关键要点

✓ 程序必须能在无GPU环境下运行（CPU回退）
✓ 自动检测和提示用户
✓ 提供清晰的安装指南
✓ 良好的错误处理和提示
✓ 性能监控和反馈

---

**文档版本**: 1.0  
**更新时间**: 2025-11-07  
**适用程序**: Mimi定制版视频翻译程序
