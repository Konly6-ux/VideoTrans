#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 更新工具构建脚本
将 edge_tts_updater_tool.py 打包成独立的 EXE
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build_directories():
    """清理构建目录"""
    print("🧹 清理构建目录...")
    
    dirs_to_clean = ['build_updater', 'dist_updater']
    for dir_name in dirs_to_clean:
        dir_path = Path(dir_name)
        if dir_path.exists():
            try:
                shutil.rmtree(dir_path)
                print(f"✅ 已清理: {dir_name}")
            except Exception as e:
                print(f"⚠️ 清理 {dir_name} 失败: {e}")

def check_dependencies():
    """检查依赖"""
    print("🔍 检查依赖...")
    
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
    except ImportError:
        print("❌ PyInstaller 未安装，正在安装...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ PyInstaller 安装完成")

def build_updater_tool():
    """构建更新工具"""
    print("\n🚀 开始构建 Edge TTS 更新工具...")
    
    current_dir = Path(__file__).parent
    
    # 检查源文件是否存在
    source_file = current_dir / "edge_tts_updater_tool.py"
    if not source_file.exists():
        print(f"❌ 源文件不存在: {source_file}")
        return False
    
    print(f"✅ 找到源文件: {source_file}")
    
    # 检查图标文件
    icon_file = current_dir / "mimi_icon.ico"
    if not icon_file.exists():
        print("⚠️ 图标文件不存在，将使用默认图标")
        icon_param = []
    else:
        print(f"✅ 找到图标文件: {icon_file}")
        icon_param = [f"--icon={icon_file}"]
    
    # 构建 PyInstaller 命令
    pyinstaller_cmd = [
        "python", "-m", "PyInstaller",
        "--onefile",  # 打包成单个 exe 文件
        "--name=EdgeTTS更新工具",  # exe 文件名
        "--console",  # 显示控制台窗口（方便查看输出）
        *icon_param,  # 图标（如果存在）
        "--distpath=dist_updater",  # 输出到 dist_updater 目录
        "--workpath=build_updater",  # 工作目录
        "--specpath=build_updater",  # spec 文件目录
        # 隐藏导入
        "--hidden-import=asyncio",
        "--hidden-import=tempfile",
        "--hidden-import=subprocess",
        "--hidden-import=requests",
        "--hidden-import=edge_tts",
        "--hidden-import=aiohttp",
        "--hidden-import=certifi",
        "--hidden-import=ssl",
        # 排除不需要的模块
        "--exclude-module=PySide6",
        "--exclude-module=PyQt5",
        "--exclude-module=tkinter",
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=pandas",
        "--exclude-module=scipy",
        "--exclude-module=torch",
        "--exclude-module=tensorflow",
        str(source_file)  # 源文件路径
    ]
    
    print("🔨 执行打包...")
    print(f"📁 工作目录: {current_dir}")
    print(f"📄 源文件: {source_file}")
    
    try:
        # 执行 PyInstaller
        result = subprocess.run(
            pyinstaller_cmd,
            cwd=current_dir,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        
        if result.returncode == 0:
            print("✅ 打包成功！")
            
            # 检查生成的 exe 文件
            exe_file = current_dir / "dist_updater" / "EdgeTTS更新工具.exe"
            if exe_file.exists():
                file_size = exe_file.stat().st_size / (1024 * 1024)  # MB
                print(f"📦 EXE 文件: {exe_file}")
                print(f"📏 文件大小: {file_size:.2f} MB")
                
                # 复制到主 dist 目录（方便使用）
                main_dist = current_dir / "dist"
                if main_dist.exists():
                    dest_file = main_dist / "EdgeTTS更新工具.exe"
                    try:
                        shutil.copy2(exe_file, dest_file)
                        print(f"📋 已复制到: {dest_file}")
                    except Exception as e:
                        print(f"⚠️ 复制失败: {e}")
                
                return True
            else:
                print("❌ EXE 文件未生成")
                return False
        else:
            print("❌ 打包失败")
            if result.stderr:
                print(f"错误信息: {result.stderr[:500]}")
            return False
    
    except Exception as e:
        print(f"❌ 打包异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("=" * 70)
    print("Edge TTS 更新工具构建脚本")
    print("=" * 70)
    print()
    
    # 1. 清理构建目录
    clean_build_directories()
    print()
    
    # 2. 检查依赖
    check_dependencies()
    print()
    
    # 3. 构建更新工具
    success = build_updater_tool()
    
    print()
    print("=" * 70)
    if success:
        print("✅ 构建完成！")
        print()
        print("生成的文件:")
        print("  - dist_updater/EdgeTTS更新工具.exe")
        print("  - dist/EdgeTTS更新工具.exe (副本)")
        print()
        print("使用方法:")
        print("  1. 双击运行 EdgeTTS更新工具.exe")
        print("  2. 按照提示更新 edge-tts")
        print("  3. 更新完成后重新构建主程序")
    else:
        print("❌ 构建失败")
    print("=" * 70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断")
    except Exception as e:
        print(f"\n\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    input("按回车键退出...")
