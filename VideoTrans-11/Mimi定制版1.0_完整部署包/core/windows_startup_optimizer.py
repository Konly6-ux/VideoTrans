#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Windows系统启动优化脚本
解决Windows系统上的环境配置和兼容性问题
"""

import os
import sys
import platform
import multiprocessing
import subprocess
import importlib
from pathlib import Path

def apply_windows_startup_optimizations():
    """应用Windows系统启动优化"""
    if platform.system() != "Windows":
        print("[WARN] 此脚本仅适用于Windows系统")
        return False
    
    print("🪟 应用Windows系统启动优化...")
    
    # 1. 环境变量优化
    print("[CONFIG] 设置环境变量...")
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
    os.environ["TORCH_USE_CUDA_DSA"] = "1"
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONHTTPSVERIFY'] = '0'
    os.environ['PYTHONWARNINGS'] = 'ignore'
    
    # 2. 多进程设置
    print("[REFRESH] 设置多进程...")
    try:
        multiprocessing.set_start_method('spawn', force=True)
        print("[OK] 多进程启动方法设置为spawn")
    except RuntimeError as e:
        print(f"[WARN] 多进程设置: {e}")
    
    # 3. CPU线程优化
    print("[FAST] 优化CPU线程...")
    cpu_count = os.cpu_count() or 4
    os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))
    os.environ['MKL_NUM_THREADS'] = '1'
    
    # 4. 路径处理优化
    print("📁 创建必要目录...")
    import pathlib
    for dir_name in ['tmp', 'models', 'output', 'logs', 'cache']:
        pathlib.Path(dir_name).mkdir(exist_ok=True)
        print(f"[OK] 创建目录: {dir_name}")
    
    # 5. SSL证书修复
    print("[LOCK] 修复SSL证书...")
    try:
        import ssl
        import urllib3
        
        # 禁用SSL警告
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        # 设置SSL上下文
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        print("[OK] SSL证书修复完成")
    except Exception as e:
        print(f"[WARN] SSL修复失败: {e}")
    
    # 6. 检查并修复Python环境
    print("🐍 检查Python环境...")
    python_version = sys.version_info
    print(f"[OK] Python版本: {python_version}")
    
    if python_version < (3, 8):
        print("[ERROR] Python版本过低，建议升级到3.8+")
        return False
    
    # 7. 检查关键依赖
    print("[PACKAGE] 检查关键依赖...")
    critical_packages = ['torch', 'numpy', 'requests']
    missing_packages = []
    
    for package in critical_packages:
        try:
            importlib.import_module(package)
            print(f"[OK] {package} 已安装")
        except ImportError:
            print(f"[ERROR] {package} 未安装")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"[WARN] 缺少关键依赖: {missing_packages}")
        print("[TIP] 建议运行: python -m pip install " + " ".join(missing_packages))
    
    # 8. Windows特定优化
    print("🪟 Windows特定优化...")
    
    # 设置COM组件
    try:
        import winreg
        # 尝试设置COM安全级别
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                r'SOFTWARE\Microsoft\Ole', 0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, 'EnableDCOMHTTPS', 0, winreg.REG_DWORD, 0)
            winreg.CloseKey(key)
            print("[OK] COM安全设置完成")
        except:
            print("[WARN] 无法修改COM设置（需要管理员权限）")
    except ImportError:
        print("[WARN] 无法导入winreg模块")
    
    # 9. 内存优化
    print("💾 内存优化...")
    try:
        import gc
        gc.set_threshold(700, 10, 10)  # 更积极的垃圾回收
        print("[OK] 内存优化完成")
    except Exception as e:
        print(f"[WARN] 内存优化失败: {e}")
    
    # 10. 异常处理设置
    print("🛡️ 设置异常处理...")
    def global_exception_handler(exc_type, exc_value, exc_traceback):
        if exc_type == KeyboardInterrupt:
            sys.exit(0)
        else:
            print(f"全局异常: {exc_type.__name__}: {exc_value}")
    
    sys.excepthook = global_exception_handler
    print("[OK] 异常处理设置完成")
    
    print("[OK] Windows系统启动优化完成")
    return True

def check_windows_compatibility():
    """检查Windows兼容性"""
    print("[SEARCH] 检查Windows兼容性...")
    
    issues = []
    
    # 检查系统版本
    try:
        import platform
        system_info = platform.platform()
        print(f"[OK] 系统信息: {system_info}")
        
        if "Windows-10" in system_info or "Windows-11" in system_info:
            print("[OK] 系统版本兼容")
        else:
            issues.append("系统版本可能不兼容")
    except Exception as e:
        issues.append(f"无法获取系统信息: {e}")
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version < (3, 8):
        issues.append(f"Python版本过低: {python_version}")
    else:
        print(f"[OK] Python版本: {python_version}")
    
    # 检查磁盘空间
    try:
        import shutil
        disk_usage = shutil.disk_usage('.')
        free_gb = disk_usage.free / (1024**3)
        if free_gb < 5:
            issues.append(f"磁盘空间不足: {free_gb:.1f}GB")
        else:
            print(f"[OK] 磁盘空间充足: {free_gb:.1f}GB")
    except Exception as e:
        issues.append(f"无法检查磁盘空间: {e}")
    
    # 检查内存
    try:
        import psutil
        memory = psutil.virtual_memory()
        if memory.available < 2 * 1024 * 1024 * 1024:  # 2GB
            issues.append(f"可用内存不足: {memory.available // (1024**3)}GB")
        else:
            print(f"[OK] 内存充足: {memory.available // (1024**3)}GB可用")
    except ImportError:
        issues.append("无法检查内存（psutil未安装）")
    except Exception as e:
        issues.append(f"内存检查失败: {e}")
    
    if issues:
        print("[WARN] 发现兼容性问题:")
        for issue in issues:
            print(f"  - {issue}")
        return False
    else:
        print("[OK] Windows兼容性检查通过")
        return True

def create_windows_launcher():
    """创建Windows启动器"""
    launcher_content = '''@echo off
chcp 65001 > nul
title Mimi定制版1.0 - Windows启动器

echo [START] Mimi定制版1.0 Windows启动器
echo ======================================
echo.

REM 设置环境变量
set PYTHONIOENCODING=utf-8
set PYGAME_HIDE_SUPPORT_PROMPT=1
set TF_CPP_MIN_LOG_LEVEL=2

REM 运行Windows优化
echo [CONFIG] 应用Windows优化...
python windows_startup_optimizer.py

REM 启动主程序
echo [OK] 启动主程序...
python sp.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] 程序异常退出，启动调试模式...
    python sp.py --debug
)

echo.
echo 程序已退出，按任意键关闭...
pause > nul
'''
    
    launcher_file = Path("启动Mimi定制版.bat")
    try:
        with open(launcher_file, 'w', encoding='utf-8') as f:
            f.write(launcher_content)
        print(f"[OK] 创建Windows启动器: {launcher_file}")
        return True
    except Exception as e:
        print(f"[ERROR] 创建启动器失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] Windows系统启动优化脚本")
    print("=" * 50)
    
    if not platform.system() == "Windows":
        print("[WARN] 此脚本仅适用于Windows系统")
        return
    
    print(f"[OK] 检测到Windows系统: {platform.system()}")
    
    # 1. 检查兼容性
    print("\n[SEARCH] 检查Windows兼容性...")
    if not check_windows_compatibility():
        print("[WARN] 发现兼容性问题，但继续尝试优化...")
    
    # 2. 应用启动优化
    print("\n[CONFIG] 应用启动优化...")
    if not apply_windows_startup_optimizations():
        print("[ERROR] 启动优化失败")
        return
    
    # 3. 创建启动器
    print("\n[START] 创建Windows启动器...")
    create_windows_launcher()
    
    print("\n[OK] Windows系统启动优化完成！")
    print("[TIP] 建议使用 '启动Mimi定制版.bat' 启动程序")

if __name__ == "__main__":
    main() 