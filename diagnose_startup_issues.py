#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主程序启动问题诊断脚本
"""

import sys
import os
import traceback
import subprocess
from pathlib import Path

def check_python_environment():
    """检查Python环境"""
    print("=" * 60)
    print("🐍 Python环境检查")
    print("=" * 60)
    print(f"Python版本: {sys.version}")
    print(f"Python路径: {sys.executable}")
    print(f"工作目录: {os.getcwd()}")
    print(f"脚本路径: {__file__}")
    print(f"PATH环境变量: {os.environ.get('PATH', '')[:200]}...")

def check_critical_imports():
    """检查关键模块导入"""
    print("\n" + "=" * 60)
    print("📦 关键模块导入检查")
    print("=" * 60)
    
    critical_modules = [
        'PySide6',
        'PySide6.QtWidgets',
        'PySide6.QtCore', 
        'PySide6.QtGui',
        'requests',
        'pymysql',
        'edge_tts',
        'pydub',
        'whisper',
        'faster_whisper',
        'openai',
        'transformers',
        'librosa',
        'soundfile',
        'scipy',
        'numpy',
        'psutil',
        'torch',
        'torchvision',
        'torchaudio'
    ]
    
    failed_imports = []
    for module in critical_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
        except Exception as e:
            print(f"⚠️  {module}: {e}")
            failed_imports.append(module)
    
    return failed_imports

def check_videotrans_module():
    """检查videotrans模块"""
    print("\n" + "=" * 60)
    print("🎬 videotrans模块检查")
    print("=" * 60)
    
    try:
        import videotrans
        print(f"✅ videotrans模块路径: {videotrans.__file__}")
        
        # 检查关键子模块
        submodules = ['util', 'license', 'translate', 'tts']
        for submod in submodules:
            try:
                __import__(f'videotrans.{submod}')
                print(f"✅ videotrans.{submod}")
            except ImportError as e:
                print(f"❌ videotrans.{submod}: {e}")
    except ImportError as e:
        print(f"❌ videotrans模块导入失败: {e}")
        return False
    
    return True

def check_qt_environment():
    """检查Qt环境"""
    print("\n" + "=" * 60)
    print("🎨 Qt环境检查")
    print("=" * 60)
    
    try:
        from PySide6.QtCore import QCoreApplication
        print("✅ PySide6.QtCore导入成功")
        
        # 检查Qt插件路径
        plugin_paths = QCoreApplication.libraryPaths()
        print(f"Qt插件路径: {plugin_paths}")
        
        # 检查环境变量
        qt_vars = ['QT_QPA_PLATFORM_PLUGIN_PATH', 'QT_PLUGIN_PATH', 'QT_QPA_PLATFORM']
        for var in qt_vars:
            value = os.environ.get(var)
            print(f"{var}: {value}")
            
    except Exception as e:
        print(f"❌ Qt环境检查失败: {e}")

def test_main_program_imports():
    """测试主程序的关键导入"""
    print("\n" + "=" * 60)
    print("🔧 主程序导入测试")
    print("=" * 60)
    
    # 模拟主程序的导入过程
    try:
        # 检查全局导入安全机制
        os.environ['VT_DISABLE_SAFE_IMPORT'] = '1'
        print("✅ 设置VT_DISABLE_SAFE_IMPORT=1")
        
        # 检查multiprocessing支持
        import multiprocessing
        multiprocessing.freeze_support()
        print("✅ multiprocessing.freeze_support()")
        
        # 检查datetime
        from datetime import datetime
        print(f"✅ datetime: {datetime.now()}")
        
        # 检查pathlib
        from pathlib import Path
        print("✅ pathlib.Path")
        
        # 检查logging
        import logging
        print("✅ logging模块")
        
        # 检查threading
        import threading
        print("✅ threading模块")
        
        # 检查json
        import json
        print("✅ json模块")
        
        # 检查tempfile
        import tempfile
        print("✅ tempfile模块")
        
        # 检查shutil
        import shutil
        print("✅ shutil模块")
        
        # 检查time
        import time
        print("✅ time模块")
        
        # 检查re
        import re
        print("✅ re模块")
        
    except Exception as e:
        print(f"❌ 主程序导入测试失败: {e}")
        traceback.print_exc()

def check_file_permissions():
    """检查文件权限"""
    print("\n" + "=" * 60)
    print("📁 文件权限检查")
    print("=" * 60)
    
    current_dir = Path.cwd()
    print(f"当前目录: {current_dir}")
    print(f"目录可读: {os.access(current_dir, os.R_OK)}")
    print(f"目录可写: {os.access(current_dir, os.W_OK)}")
    print(f"目录可执行: {os.access(current_dir, os.X_OK)}")
    
    # 检查关键文件
    key_files = ['sp.py', 'videotrans', 'requirements.txt']
    for file_name in key_files:
        file_path = current_dir / file_name
        if file_path.exists():
            print(f"{file_name}: 存在")
            print(f"  - 可读: {os.access(file_path, os.R_OK)}")
            print(f"  - 可写: {os.access(file_path, os.W_OK)}")
        else:
            print(f"{file_name}: 不存在")

def run_main_program_test():
    """尝试运行主程序"""
    print("\n" + "=" * 60)
    print("🚀 主程序启动测试")
    print("=" * 60)
    
    try:
        # 尝试导入主程序模块
        print("尝试导入主程序...")
        
        # 保存原始环境变量
        original_env = os.environ.copy()
        
        # 设置必要的环境变量
        os.environ['VT_DISABLE_SAFE_IMPORT'] = '1'
        os.environ['PYTHONUTF8'] = '1'
        
        # 尝试导入主程序
        import sp
        print("✅ 主程序模块导入成功")
        
        # 检查关键变量
        if hasattr(sp, 'DEBUG_MODE'):
            print(f"DEBUG_MODE: {sp.DEBUG_MODE}")
        else:
            print("❌ DEBUG_MODE未定义")
            
        if hasattr(sp, 'LICENSE_AVAILABLE'):
            print(f"LICENSE_AVAILABLE: {sp.LICENSE_AVAILABLE}")
        else:
            print("❌ LICENSE_AVAILABLE未定义")
            
        # 检查StartWindow类
        if hasattr(sp, 'StartWindow'):
            print("✅ StartWindow类存在")
        else:
            print("❌ StartWindow类不存在")
            
        # 恢复环境变量
        os.environ.clear()
        os.environ.update(original_env)
        
    except Exception as e:
        print(f"❌ 主程序启动测试失败: {e}")
        traceback.print_exc()

def main():
    """主诊断函数"""
    print("🔍 VideoTrans主程序启动问题诊断")
    print("=" * 80)
    
    check_python_environment()
    failed_imports = check_critical_imports()
    videotrans_ok = check_videotrans_module()
    check_qt_environment()
    test_main_program_imports()
    check_file_permissions()
    run_main_program_test()
    
    print("\n" + "=" * 80)
    print("📋 诊断总结")
    print("=" * 80)
    
    if failed_imports:
        print(f"❌ 失败的模块导入: {len(failed_imports)}个")
        for module in failed_imports:
            print(f"  - {module}")
        print("\n💡 建议:")
        print("  1. 运行 'python 完全完全依赖脚本.py' 重新安装依赖")
        print("  2. 检查网络连接和pip源设置")
        print("  3. 确保Python版本兼容性")
    else:
        print("✅ 所有关键模块导入成功")
    
    if not videotrans_ok:
        print("❌ videotrans模块有问题")
        print("💡 建议检查videotrans目录结构")
    else:
        print("✅ videotrans模块正常")
    
    print("\n🎯 下一步操作:")
    print("1. 如果上述检查都通过，尝试直接运行: python sp.py")
    print("2. 如果仍有问题，查看详细的错误信息")
    print("3. 检查是否有防火墙或杀毒软件阻止程序运行")

if __name__ == "__main__":
    main()
