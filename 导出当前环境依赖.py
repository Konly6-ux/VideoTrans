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
    
    # 创建 Python 安装脚本
    installer_py = Path("用户端依赖安装器.py")
    with open(installer_py, 'w', encoding='utf-8') as f:
        f.write('''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 用户端依赖安装器
自动安装所有必需的依赖包（精确版本）
"""

import subprocess
import sys
from pathlib import Path

def install_dependencies():
    """安装依赖"""
    print("=" * 60)
    print("   VideoTrans 用户端依赖安装器")
    print("=" * 60)
    print()
    
    # 检查 requirements_exact.txt 是否存在
    requirements_file = Path("requirements_exact.txt")
    if not requirements_file.exists():
        print("❌ 未找到 requirements_exact.txt 文件")
        print("   请确保该文件与此脚本在同一目录")
        input("\\n按回车键退出...")
        return False
    
    print(f"✅ 找到依赖文件: {requirements_file}")
    print()
    
    # 升级 pip
    print("📦 升级 pip 到最新版本...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
            check=True
        )
        print("✅ pip 升级完成")
    except Exception as e:
        print(f"⚠️ pip 升级失败: {e}")
        print("   继续安装依赖...")
    
    print()
    
    # 安装依赖
    print("📦 开始安装依赖...")
    print("⏳ 这可能需要 10-30 分钟，请耐心等待...")
    print()
    
    try:
        # 使用 pip install -r 安装所有依赖
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            check=True
        )
        print()
        print("✅ 所有依赖安装完成！")
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print(f"❌ 依赖安装失败: {e}")
        print()
        print("💡 建议:")
        print("   1. 检查网络连接")
        print("   2. 尝试使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   3. 手动安装失败的包:")
        print("      pip install <package_name>")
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
        'requests': 'requests'
    }
    
    failed = []
    
    for name, module in key_packages.items():
        try:
            __import__(module)
            print(f"✅ {name} 已安装")
        except ImportError:
            print(f"❌ {name} 未安装")
            failed.append(name)
    
    print()
    
    if failed:
        print(f"❌ {len(failed)} 个依赖未正确安装:")
        for pkg in failed:
            print(f"   • {pkg}")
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
        print("   安装失败，请检查错误信息")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
''')
    
    print(f"✅ Python 安装脚本已创建: {installer_py}")
    
    # 创建 BAT 启动脚本
    installer_bat = Path("一键安装所有依赖-精确版本.bat")
    with open(installer_bat, 'w', encoding='utf-8') as f:
        f.write('''@echo off
chcp 65001 >nul
title VideoTrans 依赖安装器（精确版本）
color 0E

echo ========================================
echo    VideoTrans 依赖安装器（精确版本）
echo ========================================
echo.
echo [提示] 此脚本将安装与开发环境完全相同的依赖版本
echo [提示] 这可能需要 10-30 分钟，请耐心等待
echo [提示] 建议在网络良好的环境下运行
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

:: 检查 requirements_exact.txt
echo [步骤 2/3] 检查依赖文件...
if not exist "requirements_exact.txt" (
    echo [错误] 未找到 requirements_exact.txt
    echo [提示] 请确保该文件与此脚本在同一目录
    pause
    exit /b 1
)
echo [成功] 找到依赖文件: requirements_exact.txt
echo.

:: 运行 Python 安装脚本
echo [步骤 3/3] 开始安装依赖...
%PYTHON_EXE% 用户端依赖安装器.py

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
        print("   • 用户端依赖安装器.py - Python 安装脚本")
        print("   • 一键安装所有依赖-精确版本.bat - BAT 启动脚本")
        print()
        print("📦 部署到用户端:")
        print("   1. 将以上 3 个文件复制到用户端")
        print("   2. 用户双击运行 '一键安装所有依赖-精确版本.bat'")
        print("   3. 等待安装完成（10-30 分钟）")
        print()
        print("✅ 用户端将获得与开发环境完全相同的依赖版本！")
        print()
    else:
        print()
        print("❌ 导出失败，请检查错误信息")
        print()

if __name__ == "__main__":
    main()
