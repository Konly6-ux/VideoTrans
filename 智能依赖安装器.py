#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 智能依赖安装器
自动检测环境并安装合适的依赖版本
"""

import subprocess
import sys
import re
from pathlib import Path

def check_cuda_available():
    """检查 CUDA 是否可用"""
    print("🔍 检测 CUDA 环境...")
    
    try:
        # 尝试运行 nvidia-smi
        result = subprocess.run(
            ["nvidia-smi"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            print("✅ 检测到 NVIDIA GPU")
            # 尝试获取 CUDA 版本
            if "CUDA Version" in result.stdout:
                cuda_match = re.search(r'CUDA Version:\s*(\d+\.\d+)', result.stdout)
                if cuda_match:
                    cuda_version = cuda_match.group(1)
                    print(f"✅ CUDA 版本: {cuda_version}")
                    return True, cuda_version
            return True, None
        else:
            print("❌ 未检测到 NVIDIA GPU")
            return False, None
            
    except FileNotFoundError:
        print("❌ 未找到 nvidia-smi 命令")
        return False, None
    except Exception as e:
        print(f"⚠️ CUDA 检测失败: {e}")
        return False, None

def install_pytorch(has_cuda=False):
    """安装 PyTorch"""
    print("\n📦 安装 PyTorch...")
    
    if has_cuda:
        print("🎮 检测到 GPU，安装 CUDA 版本的 PyTorch...")
        # 安装 CUDA 版本
        pytorch_packages = [
            "torch==2.1.0",
            "torchaudio==2.1.0", 
            "torchvision==0.16.0"
        ]
        
        # 使用 PyTorch 官方源
        extra_index = "--extra-index-url=https://download.pytorch.org/whl/cu121"
        
        try:
            cmd = [sys.executable, "-m", "pip", "install"] + pytorch_packages + [extra_index]
            subprocess.run(cmd, check=True)
            print("✅ PyTorch (CUDA 版本) 安装成功")
            return True
        except subprocess.CalledProcessError:
            print("⚠️ CUDA 版本安装失败，尝试 CPU 版本...")
            return install_pytorch_cpu()
    else:
        print("💻 未检测到 GPU，安装 CPU 版本的 PyTorch...")
        return install_pytorch_cpu()

def install_pytorch_cpu():
    """安装 CPU 版本的 PyTorch"""
    pytorch_packages = [
        "torch==2.1.0",
        "torchaudio==2.1.0",
        "torchvision==0.16.0"
    ]
    
    try:
        cmd = [sys.executable, "-m", "pip", "install"] + pytorch_packages
        subprocess.run(cmd, check=True)
        print("✅ PyTorch (CPU 版本) 安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ PyTorch 安装失败: {e}")
        return False

def create_filtered_requirements():
    """创建过滤后的 requirements 文件（移除 PyTorch）"""
    print("\n📝 准备依赖列表...")
    
    requirements_file = Path("requirements_exact.txt")
    if not requirements_file.exists():
        print("❌ 未找到 requirements_exact.txt")
        return None
    
    filtered_file = Path("requirements_filtered.txt")
    
    # 需要排除的包（会单独安装）
    exclude_packages = [
        'torch',
        'torchaudio',
        'torchvision',
        'pyinstaller',  # 用户端不需要
        'altgraph',  # PyInstaller 依赖
    ]
    
    with open(requirements_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    filtered_lines = []
    for line in lines:
        line = line.strip()
        # 跳过注释和空行
        if not line or line.startswith('#'):
            filtered_lines.append(line)
            continue
        
        # 检查是否是需要排除的包
        package_name = line.split('==')[0].split('[')[0].lower()
        if not any(package_name.startswith(pkg.lower()) for pkg in exclude_packages):
            filtered_lines.append(line)
    
    with open(filtered_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(filtered_lines))
    
    print(f"✅ 已创建过滤后的依赖列表: {filtered_file}")
    return filtered_file

def install_dependencies():
    """安装依赖"""
    print("=" * 60)
    print("   VideoTrans 智能依赖安装器")
    print("=" * 60)
    print()
    
    # 检查 requirements_exact.txt 是否存在
    requirements_file = Path("requirements_exact.txt")
    if not requirements_file.exists():
        print("❌ 未找到 requirements_exact.txt 文件")
        print("   请确保该文件与此脚本在同一目录")
        return False
    
    print(f"✅ 找到依赖文件: {requirements_file}")
    print()
    
    # 升级 pip
    print("📦 升级 pip 到最新版本...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
            check=True,
            capture_output=True
        )
        print("✅ pip 升级完成")
    except Exception as e:
        print(f"⚠️ pip 升级失败: {e}")
        print("   继续安装依赖...")
    
    print()
    
    # 检测 CUDA
    has_cuda, cuda_version = check_cuda_available()
    print()
    
    # 创建过滤后的 requirements 文件
    filtered_file = create_filtered_requirements()
    if not filtered_file:
        return False
    
    print()
    
    # 先安装 PyTorch
    if not install_pytorch(has_cuda):
        print("⚠️ PyTorch 安装失败，但继续安装其他依赖...")
    
    print()
    
    # 安装其他依赖
    print("📦 安装其他依赖...")
    print("⏳ 这可能需要 10-30 分钟，请耐心等待...")
    print()
    
    try:
        # 使用过滤后的 requirements 文件
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(filtered_file)],
            check=True
        )
        print()
        print("✅ 所有依赖安装完成！")
        
        # 清理临时文件
        if filtered_file.exists():
            filtered_file.unlink()
        
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print(f"❌ 部分依赖安装失败")
        print()
        print("💡 建议:")
        print("   1. 检查网络连接")
        print("   2. 尝试使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   3. 查看上方错误信息，手动安装失败的包")
        print()
        
        # 清理临时文件
        if filtered_file and filtered_file.exists():
            filtered_file.unlink()
        
        return False
    except Exception as e:
        print()
        print(f"❌ 发生错误: {e}")
        
        # 清理临时文件
        if filtered_file and filtered_file.exists():
            filtered_file.unlink()
        
        return False

def verify_installation():
    """验证安装"""
    print()
    print("=" * 60)
    print("   验证依赖安装")
    print("=" * 60)
    print()
    
    # 关键依赖列表
    key_packages = {
        'PySide6': 'PySide6',
        'edge-tts': 'edge_tts',
        'PyTorch': 'torch',
        'NumPy': 'numpy',
        'OpenCV': 'cv2',
        'pydub': 'pydub',
        'aiohttp': 'aiohttp',
        'websockets': 'websockets',
        'certifi': 'certifi',
        'requests': 'requests',
        'faster-whisper': 'faster_whisper',
    }
    
    failed = []
    
    for name, module in key_packages.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', '未知')
            print(f"✅ {name:20s} {version}")
        except ImportError:
            print(f"❌ {name:20s} 未安装")
            failed.append(name)
    
    print()
    
    # 检查 CUDA 可用性
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA 可用")
            print(f"   GPU 数量: {torch.cuda.device_count()}")
            print(f"   GPU 名称: {torch.cuda.get_device_name(0)}")
        else:
            print(f"⚠️ CUDA 不可用（将使用 CPU 模式）")
    except Exception as e:
        print(f"⚠️ 无法检测 CUDA: {e}")
    
    print()
    
    if failed:
        print(f"❌ {len(failed)} 个依赖未正确安装:")
        for pkg in failed:
            print(f"   • {pkg}")
        print()
        print("💡 请手动安装失败的包:")
        for pkg in failed:
            print(f"   pip install {pkg}")
        return False
    else:
        print("✅ 所有关键依赖已正确安装！")
        return True

def main():
    """主函数"""
    success = install_dependencies()
    
    if success:
        verify_installation()
    
    print()
    print("=" * 60)
    if success:
        print("   安装完成！")
        print()
        print("📋 下一步:")
        print("   1. 运行 '自动检测并更新EdgeTTS.bat' 确保 Edge TTS 可用")
        print("   2. 运行 '启动主程序-源码模式.bat' 启动程序")
    else:
        print("   安装未完全成功，请检查错误信息")
        print()
        print("💡 常见解决方案:")
        print("   1. 使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   2. 手动安装失败的包:")
        print("      pip install <package_name>")
        print("   3. 检查网络连接")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
