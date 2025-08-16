#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA预打包脚本
预下载CUDA相关文件，准备打包到exe中
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import urllib.request
import zipfile

def create_cuda_package():
    """创建CUDA预打包文件"""
    print("🚀 开始创建CUDA预打包文件...")
    
    # 创建cuda_package目录
    cuda_dir = Path("cuda_package")
    if cuda_dir.exists():
        shutil.rmtree(cuda_dir)
    cuda_dir.mkdir()
    
    # 创建子目录
    (cuda_dir / "bin").mkdir()
    (cuda_dir / "lib").mkdir()
    (cuda_dir / "include").mkdir()
    
    print("📁 创建目录结构完成")
    
    # 方案1：从系统CUDA安装目录复制文件
    if copy_system_cuda_files(cuda_dir):
        print("✅ 从系统复制CUDA文件成功")
        return True
    
    # 方案2：下载预编译的CUDA运行时
    if download_cuda_runtime(cuda_dir):
        print("✅ 下载CUDA运行时成功")
        return True
    
    # 方案3：创建最小CUDA包
    if create_minimal_cuda_package(cuda_dir):
        print("✅ 创建最小CUDA包成功")
        return True
    
    print("❌ 所有方案都失败了")
    return False

def copy_system_cuda_files(cuda_dir):
    """从系统CUDA安装目录复制文件"""
    try:
        # 常见的CUDA安装路径
        cuda_paths = [
            "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v12.1",
            "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v12.0",
            "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11.8",
            os.environ.get("CUDA_PATH", ""),
            os.environ.get("CUDA_HOME", "")
        ]
        
        for cuda_path in cuda_paths:
            if cuda_path and os.path.exists(cuda_path):
                print(f"🔍 发现CUDA安装路径: {cuda_path}")
                
                # 复制关键文件
                files_to_copy = [
                    ("bin/cuda_runtime.dll", "bin/"),
                    ("bin/cublas64_12.dll", "bin/"),
                    ("bin/cudnn64_8.dll", "bin/"),
                    ("lib/x64/cuda_runtime.lib", "lib/"),
                    ("lib/x64/cublas64_12.lib", "lib/"),
                    ("include/cuda_runtime.h", "include/")
                ]
                
                for src_file, dst_dir in files_to_copy:
                    src_path = os.path.join(cuda_path, src_file)
                    dst_path = cuda_dir / dst_dir / os.path.basename(src_file)
                    
                    if os.path.exists(src_path):
                        shutil.copy2(src_path, dst_path)
                        print(f"✅ 复制: {src_file}")
                
                return True
        
        return False
        
    except Exception as e:
        print(f"⚠️ 复制系统CUDA文件失败: {e}")
        return False

def download_cuda_runtime(cuda_dir):
    """下载预编译的CUDA运行时"""
    try:
        print("📥 尝试下载CUDA运行时...")
        
        # 这里可以添加实际的下载逻辑
        # 由于版权和许可限制，建议用户从官方渠道下载
        
        print("ℹ️ 由于版权限制，无法自动下载CUDA运行时")
        print("💡 建议用户手动安装CUDA Toolkit")
        
        return False
        
    except Exception as e:
        print(f"❌ 下载CUDA运行时失败: {e}")
        return False

def create_minimal_cuda_package(cuda_dir):
    """创建最小CUDA包（仅包含必要的配置文件）"""
    try:
        print("🔧 创建最小CUDA包...")
        
        # 创建CUDA配置文件
        cuda_config = cuda_dir / "cuda_config.json"
        config_content = {
            "cuda_version": "12.1",
            "supported_architectures": ["sm_60", "sm_70", "sm_75", "sm_80", "sm_86", "sm_89"],
            "runtime_libraries": [
                "cuda_runtime.dll",
                "cublas64_12.dll",
                "cudnn64_8.dll"
            ],
            "note": "这是一个最小CUDA包，需要用户安装完整的CUDA Toolkit"
        }
        
        import json
        with open(cuda_config, 'w', encoding='utf-8') as f:
            json.dump(config_content, f, indent=2, ensure_ascii=False)
        
        # 创建安装说明
        readme_file = cuda_dir / "README.txt"
        readme_content = """CUDA预打包文件说明

这个目录包含了CUDA运行时的配置文件。

要启用GPU加速，请：

1. 下载并安装CUDA Toolkit 12.1
   - 访问: https://developer.nvidia.com/cuda-12-1-0-download-archive
   - 选择Windows版本，按照安装向导完成安装

2. 安装GPU版本的PyTorch
   pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121

3. 重启程序，启用GPU加速

注意：这些文件仅用于配置，实际的CUDA运行时需要从NVIDIA官方下载安装。
"""
        
        with open(readme_file, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print("✅ 最小CUDA包创建完成")
        return True
        
    except Exception as e:
        print(f"❌ 创建最小CUDA包失败: {e}")
        return False

def create_installer_script():
    """创建CUDA安装脚本"""
    try:
        print("📝 创建CUDA安装脚本...")
        
        installer_script = """@echo off
echo 正在安装CUDA环境...

REM 检查是否已安装CUDA
where nvcc >nul 2>nul
if %errorlevel% == 0 (
    echo CUDA已安装，版本:
    nvcc --version
    goto :check_pytorch
)

echo CUDA未安装，正在下载...

REM 下载CUDA Toolkit
echo 请访问以下链接下载CUDA Toolkit 12.1:
echo https://developer.nvidia.com/cuda-12-1-0-download-archive
echo.
echo 下载完成后，请手动安装，然后重新运行此脚本
pause
exit /b 1

:check_pytorch
echo.
echo 检查PyTorch...
python -c "import torch; print('PyTorch版本:', torch.__version__); print('CUDA可用:', torch.cuda.is_available())" 2>nul
if %errorlevel% == 0 (
    echo PyTorch已安装
) else (
    echo PyTorch未安装，正在安装GPU版本...
    pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
)

echo.
echo CUDA环境配置完成！
echo 请重启程序以启用GPU加速
pause
"""
        
        with open("install_cuda.bat", 'w', encoding='gbk') as f:
            f.write(installer_script)
        
        print("✅ CUDA安装脚本创建完成: install_cuda.bat")
        return True
        
    except Exception as e:
        print(f"❌ 创建CUDA安装脚本失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 VideoTrans CUDA预打包工具")
    print("=" * 50)
    
    # 创建CUDA包
    if create_cuda_package():
        print("\n✅ CUDA预打包完成！")
        
        # 创建安装脚本
        create_installer_script()
        
        print("\n📦 打包说明:")
        print("1. 将 cuda_package 目录复制到dist文件夹中")
        print("2. 在PyInstaller中添加 --add-data 'cuda_package;cuda_package'")
        print("3. 用户运行exe时，程序会自动检测CUDA包")
        print("4. 如果CUDA不可用，会提示用户运行 install_cuda.bat")
        
        # 显示目录结构
        print("\n📁 创建的目录结构:")
        cuda_dir = Path("cuda_package")
        for root, dirs, files in os.walk(cuda_dir):
            level = root.replace(str(cuda_dir), '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                print(f"{subindent}{file}")
    else:
        print("\n❌ CUDA预打包失败")
        print("💡 建议用户手动安装CUDA Toolkit")

if __name__ == "__main__":
    main() 