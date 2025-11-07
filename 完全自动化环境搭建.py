"""
VideoTrans 完全自动化环境搭建脚本
适用于全新克隆的代码或需要完全重建环境的情况

使用方法：
1. 克隆代码: git clone <repo>
2. 进入目录: cd VideoTrans
3. 运行此脚本: python 完全自动化环境搭建.py
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import time

class Colors:
    """终端颜色"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}")
    print(f"{text}")
    print(f"{'='*70}{Colors.END}\n")

def print_step(step, total, text):
    print(f"{Colors.BLUE}[{step}/{total}] {text}{Colors.END}")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def run_command(cmd, description, check=True, timeout=300):
    """执行命令"""
    print(f"  执行: {description}")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding='utf-8',
            errors='ignore'
        )
        
        if check and result.returncode != 0:
            print_error(f"{description} 失败")
            if result.stderr:
                print(f"  错误: {result.stderr[:200]}")
            return False
        
        print_success(f"{description} 完成")
        return True
        
    except subprocess.TimeoutExpired:
        print_error(f"{description} 超时")
        return False
    except Exception as e:
        print_error(f"{description} 异常: {e}")
        return False

def check_python_version():
    """检查 Python 版本"""
    version = sys.version_info
    if version.major != 3 or version.minor != 11:
        print_warning(f"当前 Python 版本: {version.major}.{version.minor}")
        print_warning("推荐使用 Python 3.11")
        response = input("是否继续？(y/n): ")
        if response.lower() != 'y':
            return False
    else:
        print_success(f"Python 版本: {version.major}.{version.minor}.{version.micro}")
    return True

def main():
    print_header("VideoTrans 完全自动化环境搭建")
    
    base_dir = Path.cwd()
    venv_dir = base_dir / ".venv"
    
    print(f"工作目录: {base_dir}")
    print(f"虚拟环境: {venv_dir}")
    
    # 步骤1: 检查 Python 版本
    print_step(1, 8, "检查 Python 版本")
    if not check_python_version():
        return False
    
    # 步骤2: 清理旧环境
    print_step(2, 8, "清理旧环境")
    if venv_dir.exists():
        print_warning("发现旧虚拟环境")
        response = input("是否删除旧环境？(y/n): ")
        if response.lower() == 'y':
            print("  正在删除...")
            try:
                shutil.rmtree(venv_dir)
                print_success("旧环境已删除")
            except Exception as e:
                print_error(f"删除失败: {e}")
                print_warning("请手动删除 .venv 文件夹后重试")
                return False
        else:
            print_warning("保留旧环境，可能导致问题")
    else:
        print_success("无需清理")
    
    # 步骤3: 创建虚拟环境
    print_step(3, 8, "创建虚拟环境")
    if not run_command(
        f'"{sys.executable}" -m venv "{venv_dir}"',
        "创建虚拟环境"
    ):
        return False
    
    # 确定路径
    if sys.platform == "win32":
        python_path = venv_dir / "Scripts" / "python.exe"
        pip_path = venv_dir / "Scripts" / "pip.exe"
    else:
        python_path = venv_dir / "bin" / "python"
        pip_path = venv_dir / "bin" / "pip"
    
    # 步骤4: 升级 pip
    print_step(4, 8, "升级 pip")
    run_command(
        f'"{python_path}" -m pip install --upgrade pip',
        "升级 pip",
        check=False
    )
    
    # 步骤5: 安装基础工具
    print_step(5, 8, "安装基础工具")
    basic_packages = ["wheel", "setuptools", "packaging"]
    for pkg in basic_packages:
        run_command(
            f'"{pip_path}" install {pkg}',
            f"安装 {pkg}",
            check=False
        )
    
    # 步骤6: 安装 PyTorch
    print_step(6, 8, "安装 PyTorch (GPU版本)")
    print_warning("这可能需要几分钟...")
    
    pytorch_cmd = f'"{pip_path}" install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121'
    if not run_command(pytorch_cmd, "安装 PyTorch GPU", check=False, timeout=600):
        print_warning("GPU版本安装失败，尝试CPU版本...")
        run_command(
            f'"{pip_path}" install torch torchvision torchaudio',
            "安装 PyTorch CPU",
            check=False,
            timeout=600
        )
    
    # 步骤7: 安装项目依赖
    print_step(7, 8, "安装项目依赖")
    
    # 核心依赖
    core_deps = [
        "PySide6>=6.5.0",
        "numpy>=1.24.0,<2.0.0",
        "requests>=2.31.0",
        "urllib3>=2.0.0",
        "aiohttp>=3.8.0",
        "pydub>=0.25.1",
        "soundfile>=0.12.1",
        "opencv-python>=4.8.0",
        "Pillow>=10.0.0",
        "tqdm>=4.66.0",
        "psutil>=5.9.0",
        "chardet>=5.2.0",
        "PyYAML>=6.0",
        "cryptography>=41.0.0",
    ]
    
    print("  安装核心依赖...")
    for dep in core_deps:
        run_command(
            f'"{pip_path}" install "{dep}"',
            f"安装 {dep.split('>=')[0]}",
            check=False
        )
    
    # 语音识别
    print("  安装语音识别...")
    asr_deps = [
        "openai-whisper",
        "faster-whisper==1.0.3",
        "librosa",
    ]
    
    for dep in asr_deps:
        run_command(
            f'"{pip_path}" install {dep}',
            f"安装 {dep}",
            check=False
        )
    
    # TTS
    print("  安装语音合成...")
    tts_deps = [
        "edge-tts",
        "gtts",
    ]
    
    for dep in tts_deps:
        run_command(
            f'"{pip_path}" install {dep}',
            f"安装 {dep}",
            check=False
        )
    
    # 其他工具
    print("  安装其他工具...")
    other_deps = [
        "pymysql",
        "moviepy",
        "pandas",
        "loguru",
        "configparser",
        '"transformers<4.45"',  # 兼容版本
    ]
    
    for dep in other_deps:
        run_command(
            f'"{pip_path}" install {dep}',
            f"安装 {dep}",
            check=False
        )
    
    # 步骤8: 验证安装
    print_step(8, 8, "验证安装")
    
    test_modules = [
        ("torch", "PyTorch"),
        ("numpy", "NumPy"),
        ("PySide6", "PySide6"),
        ("faster_whisper", "Faster-Whisper"),
        ("pymysql", "PyMySQL"),
        ("edge_tts", "Edge-TTS"),
        ("cv2", "OpenCV"),
        ("pydub", "Pydub"),
    ]
    
    success_count = 0
    for module, name in test_modules:
        result = subprocess.run(
            [str(python_path), "-c", f"import {module}"],
            capture_output=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print_success(f"{name} 可用")
            success_count += 1
        else:
            print_error(f"{name} 不可用")
    
    # 总结
    print_header("安装完成")
    
    print(f"成功安装: {success_count}/{len(test_modules)} 个模块")
    
    if success_count == len(test_modules):
        print_success("✅ 所有依赖安装成功！")
        print("\n下一步:")
        print(f"  1. 激活环境: {venv_dir}\\Scripts\\activate (Windows)")
        print(f"  2. 运行程序: {python_path} sp.py")
        return True
    elif success_count >= len(test_modules) * 0.8:
        print_warning("⚠️ 大部分依赖已安装，但有些缺失")
        print("  程序可能可以运行，但某些功能不可用")
        return True
    else:
        print_error("❌ 多个依赖安装失败")
        print("  建议检查网络连接或使用国内镜像")
        return False

if __name__ == "__main__":
    try:
        success = main()
        
        print("\n按任意键退出...")
        input()
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\n用户取消操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n发生错误: {e}")
        import traceback
        traceback.print_exc()
        
        print("\n按任意键退出...")
        input()
        sys.exit(1)
