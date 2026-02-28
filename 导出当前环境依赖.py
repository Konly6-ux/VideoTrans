#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导出当前开发环境的所有依赖及其精确版本
生成用户端可用的依赖安装脚本
"""

import subprocess
import sys
from pathlib import Path

def export_dependencies():
    """导出当前环境的所有依赖"""
    print("🔍 正在导出当前环境的依赖...")
    
    try:
        # 使用 pip freeze 获取所有已安装的包及其版本
        result = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=True
        )
        
        dependencies = result.stdout.strip().split('\n')
        
        # 过滤掉一些不需要的包
        exclude_packages = [
            'pip',
            'setuptools',
            'wheel',
            'pyinstaller',  # 用户端不需要
        ]
        
        filtered_deps = []
        for dep in dependencies:
            if dep and not any(dep.lower().startswith(pkg.lower()) for pkg in exclude_packages):
                filtered_deps.append(dep)
        
        print(f"✅ 找到 {len(filtered_deps)} 个依赖包")
        
        # 保存到 requirements_exact.txt
        requirements_file = Path("requirements_exact.txt")
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write("# VideoTrans 精确依赖列表\n")
            f.write("# 此文件由开发环境自动生成，包含所有依赖的精确版本\n")
            f.write("# 生成时间: " + subprocess.run(
                ["python", "-c", "import datetime; print(datetime.datetime.now())"],
                capture_output=True,
                text=True
            ).stdout.strip() + "\n\n")
            
            for dep in filtered_deps:
                f.write(dep + '\n')
        
        print(f"✅ 依赖列表已保存到: {requirements_file}")
        
        # 显示关键依赖的版本
        print("\n📋 关键依赖版本:")
        key_packages = [
            'PySide6',
            'edge-tts',
            'torch',
            'torchaudio',
            'torchvision',
            'numpy',
            'opencv-python',
            'pydub',
            'aiohttp',
            'websockets',
            'certifi',
            'requests'
        ]
        
        for pkg in key_packages:
            for dep in filtered_deps:
                if dep.lower().startswith(pkg.lower()):
                    print(f"   • {dep}")
                    break
        
        return requirements_file
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 导出依赖失败: {e}")
        return None
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return None

def create_user_installer():
    """创建用户端依赖安装脚本"""
    print("\n🔧 创建用户端依赖安装脚本...")
    
    # 创建修复版 Python 安装脚本
    installer_py = Path("修复pip并安装依赖.py")
    with open(installer_py, 'w', encoding='utf-8') as f:
        f.write('''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 依赖安装器（带 pip 修复）
自动修复 pip 问题并安装所有依赖
"""

import subprocess
import sys
import os
import urllib.request
from pathlib import Path

def fix_pip():
    """修复 pip 模块"""
    print("🔧 检测并修复 pip...")
    
    # 检查 pip 是否可用
    try:
        import pip
        print("✅ pip 模块可用")
        return True
    except ImportError:
        print("❌ pip 模块不可用，开始修复...")
    
    # 方法 1: 使用 ensurepip
    print("\\n[方法 1] 尝试使用 ensurepip 修复...")
    try:
        subprocess.run([sys.executable, "-m", "ensurepip", "--default-pip"], check=True)
        print("✅ ensurepip 修复成功")
        return True
    except Exception as e:
        print(f"⚠️ ensurepip 修复失败: {e}")
    
    # 方法 2: 下载 get-pip.py
    print("\\n[方法 2] 尝试下载 get-pip.py...")
    try:
        get_pip_url = "https://bootstrap.pypa.io/get-pip.py"
        get_pip_file = Path("get-pip.py")
        
        print(f"📥 正在下载: {get_pip_url}")
        urllib.request.urlretrieve(get_pip_url, get_pip_file)
        print("✅ 下载完成")
        
        print("🔧 正在安装 pip...")
        subprocess.run([sys.executable, str(get_pip_file)], check=True)
        print("✅ pip 安装成功")
        
        # 清理临时文件
        if get_pip_file.exists():
            get_pip_file.unlink()
        
        return True
    except Exception as e:
        print(f"⚠️ get-pip.py 修复失败: {e}")
    
    # 方法 3: 使用国内镜像下载 get-pip.py
    print("\\n[方法 3] 尝试使用国内镜像下载 get-pip.py...")
    try:
        get_pip_url = "https://mirrors.aliyun.com/pypi/get-pip.py"
        get_pip_file = Path("get-pip.py")
        
        print(f"📥 正在下载: {get_pip_url}")
        urllib.request.urlretrieve(get_pip_url, get_pip_file)
        print("✅ 下载完成")
        
        print("🔧 正在安装 pip...")
        subprocess.run([sys.executable, str(get_pip_file)], check=True)
        print("✅ pip 安装成功")
        
        # 清理临时文件
        if get_pip_file.exists():
            get_pip_file.unlink()
        
        return True
    except Exception as e:
        print(f"⚠️ 国内镜像修复失败: {e}")
    
    print("\\n❌ 所有 pip 修复方法都失败了")
    print("\\n💡 手动修复方法:")
    print("   1. 重新安装 Python（勾选 'pip' 组件）")
    print("   2. 或访问: https://bootstrap.pypa.io/get-pip.py")
    print("   3. 下载后运行: python get-pip.py")
    return False

def install_dependencies():
    """安装依赖"""
    print("\\n" + "=" * 60)
    print("   VideoTrans 依赖安装器")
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
    
    # 修复 pip
    if not fix_pip():
        return False
    
    print()
    
    # 升级 pip
    print("📦 升级 pip 到最新版本...")
    try:
        # 尝试使用 python -m pip
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
            check=True,
            capture_output=True
        )
        print("✅ pip 升级完成")
    except Exception as e:
        print(f"⚠️ pip 升级失败: {e}")
        # 尝试直接使用 pip 命令
        try:
            subprocess.run(
                ["pip", "install", "--upgrade", "pip"],
                check=True,
                capture_output=True
            )
            print("✅ pip 升级完成（使用直接命令）")
        except Exception as e2:
            print(f"⚠️ pip 升级失败: {e2}")
            print("   继续安装依赖...")
    
    print()
    
    # 安装依赖
    print("📦 开始安装依赖...")
    print("⏳ 这可能需要 10-30 分钟，请耐心等待...")
    print()
    
    try:
        # 尝试使用 python -m pip
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            check=True
        )
        print()
        print("✅ 所有依赖安装完成！")
        return True
        
    except subprocess.CalledProcessError:
        print()
        print("⚠️ 使用 python -m pip 安装失败，尝试直接使用 pip 命令...")
        
        # 尝试直接使用 pip 命令
        try:
            subprocess.run(
                ["pip", "install", "-r", str(requirements_file)],
                check=True
            )
            print()
            print("✅ 所有依赖安装完成！")
            return True
        except subprocess.CalledProcessError as e:
            print()
            print(f"❌ 依赖安装失败")
            print()
            print("💡 建议:")
            print("   1. 检查网络连接")
            print("   2. 尝试使用国内镜像源:")
            print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
            print("   3. 手动安装:")
            print(f"      pip install -r {requirements_file}")
            return False
    except Exception as e:
        print()
        print(f"❌ 发生错误: {e}")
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
        print("   1. 重新安装 Python（确保勾选 pip 组件）")
        print("   2. 使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   3. 手动安装失败的包:")
        print("      pip install <package_name>")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
''')
    
    print(f"✅ Python 安装脚本已创建: {installer_py}")
    
    # 创建修复版 BAT 启动脚本
    installer_bat = Path("一键安装所有依赖-修复版.bat")
    with open(installer_bat, 'w', encoding='utf-8') as f:
        f.write('''@echo off
chcp 65001 >nul
title VideoTrans 依赖安装器（修复版）
color 0E

echo ========================================
echo    VideoTrans 依赖安装器（修复版）
echo ========================================
echo.
echo [提示] 此脚本将自动修复 pip 问题并安装所有依赖
echo [提示] 这可能需要 10-30 分钟，请耐心等待
echo [提示] 建议在网络良好的环境下运行
echo.
echo [特性]
echo   • 自动检测并修复 pip 问题
echo   • 使用与开发环境完全相同的依赖版本
echo   • 详细的安装进度和错误提示
echo.

:: 检查是否以管理员权限运行
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [警告] 未以管理员权限运行
    echo [建议] 右键选择"以管理员身份运行"以获得最佳效果
    echo.
    choice /C YN /M "是否继续（不推荐）"
    if !errorlevel! equ 2 exit /b 1
    echo.
)

:: 查找 Python
echo [步骤 1/3] 正在查找 Python...
set PYTHON_EXE=
for %%p in (python.exe python3.exe py.exe) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_EXE=%%p
        goto :found_python
    )
)

echo [错误] 未找到 Python！
echo.
echo [解决方案]
echo 1. 下载并安装 Python 3.8 或更高版本
echo 2. 下载地址: https://www.python.org/downloads/
echo 3. 安装时务必勾选 "Add Python to PATH"
echo.
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

:: 检查依赖文件
echo [步骤 2/3] 检查依赖文件...
if not exist "requirements_exact.txt" (
    echo [错误] 未找到 requirements_exact.txt
    echo [提示] 请确保该文件与此脚本在同一目录
    pause
    exit /b 1
)
echo [成功] 找到依赖文件: requirements_exact.txt
echo.

:: 检查安装脚本
if not exist "修复pip并安装依赖.py" (
    echo [错误] 未找到 修复pip并安装依赖.py
    echo [提示] 请确保该文件与此脚本在同一目录
    pause
    exit /b 1
)
echo [成功] 找到安装脚本: 修复pip并安装依赖.py
echo.

:: 运行安装脚本
echo [步骤 3/3] 开始安装...
echo.
%PYTHON_EXE% 修复pip并安装依赖.py

echo.
echo 按任意键退出...
pause >nul
exit /b 0
''')
    
    print(f"✅ BAT 启动脚本已创建: {installer_bat}")

def main():
    """主函数"""
    print("=" * 60)
    print("   VideoTrans 依赖导出工具")
    print("=" * 60)
    print()
    
    # 导出依赖
    requirements_file = export_dependencies()
    
    if requirements_file:
        # 创建用户端安装脚本
        create_user_installer()
        
        print()
        print("=" * 60)
        print("   导出完成！")
        print("=" * 60)
        print()
        print("📋 生成的文件:")
        print("   • requirements_exact.txt - 精确依赖列表")
        print("   • 修复pip并安装依赖.py - Python 安装脚本（带 pip 修复）")
        print("   • 一键安装所有依赖-修复版.bat - BAT 启动脚本")
        print()
        print("📦 部署到用户端:")
        print("   1. 将以上 3 个文件复制到用户端")
        print("   2. 用户双击运行 '一键安装所有依赖-修复版.bat'")
        print("   3. 脚本会自动检测并修复 pip 问题")
        print("   4. 等待安装完成（10-30 分钟）")
        print()
        print("✅ 用户端将获得与开发环境完全相同的依赖版本！")
        print("✅ 自动修复 pip 模块缺失问题！")
        print()
    else:
        print()
        print("❌ 导出失败，请检查错误信息")
        print()

if __name__ == "__main__":
    main()
