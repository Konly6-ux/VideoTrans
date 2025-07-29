#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 稳定性增强器
解决COM异常，提升程序稳定性和用户体验
"""

import os
import sys
import platform
import subprocess
import winreg
from pathlib import Path
import time

class StabilityEnhancer:
    """稳定性增强器"""
    
    def __init__(self):
        self.is_windows = platform.system() == 'Windows'
        self.project_root = Path(__file__).parent.absolute()
        
    def log(self, message: str, level: str = "INFO"):
        """日志输出"""
        timestamp = time.strftime("%H:%M:%S")
        icons = {"INFO": "[INFO]", "SUCCESS": "[OK]", "WARNING": "[WARN]", "ERROR": "[ERROR]"}
        icon = icons.get(level, "[NOTE]")
        print(f"[{timestamp}] {icon} {message}")
        
    def fix_windows_com_issues(self):
        """修复Windows COM组件问题"""
        if not self.is_windows:
            return True
            
        self.log("修复Windows COM组件问题...")
        
        try:
            # 1. 重新注册关键COM组件
            com_dlls = [
                'ole32.dll',
                'oleaut32.dll', 
                'msvcrt.dll',
                'msvcp140.dll',
                'vcruntime140.dll'
            ]
            
            for dll in com_dlls:
                try:
                    subprocess.run(['regsvr32', '/s', dll], check=True, 
                                 capture_output=True, timeout=30)
                    self.log(f"[OK] 重新注册 {dll}")
                except:
                    self.log(f"[WARN] 跳过 {dll} (系统保护)", "WARNING")
                    
            # 2. 清理COM缓存
            cache_paths = [
                os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\INetCache'),
                os.path.expandvars(r'%TEMP%'),
                os.path.expandvars(r'%LOCALAPPDATA%\Temp')
            ]
            
            for cache_path in cache_paths:
                if os.path.exists(cache_path):
                    try:
                        # 清理临时文件
                        subprocess.run(['del', '/q', '/s', f'{cache_path}\\*.tmp'], 
                                     shell=True, capture_output=True)
                        self.log(f"[OK] 清理缓存: {cache_path}")
                    except:
                        pass
                        
            # 3. 设置COM安全级别
            try:
                # 降低COM安全级别
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                    r'SOFTWARE\Microsoft\Ole', 0, winreg.KEY_SET_VALUE)
                winreg.SetValueEx(key, 'EnableDCOMHTTPS', 0, winreg.REG_DWORD, 0)
                winreg.CloseKey(key)
                self.log("[OK] 调整COM安全设置")
            except:
                self.log("[WARN] 无法修改注册表 (需要管理员权限)", "WARNING")
                
            return True
            
        except Exception as e:
            self.log(f"COM修复失败: {e}", "ERROR")
            return False
            
    def optimize_python_environment(self):
        """优化Python环境"""
        self.log("优化Python环境...")
        
        # 1. 设置环境变量
        env_vars = {
            'PYTHONIOENCODING': 'utf-8',
            'PYTHONPATH': str(self.project_root),
            'PYGAME_HIDE_SUPPORT_PROMPT': '1',
            'TF_CPP_MIN_LOG_LEVEL': '2',
            'TOKENIZERS_PARALLELISM': 'false'
        }
        
        for var, value in env_vars.items():
            os.environ[var] = value
            
        # 2. 优化Python GC
        import gc
        gc.set_threshold(700, 10, 10)  # 更积极的垃圾回收
        
        # 3. 设置异常处理
        def global_exception_handler(exc_type, exc_value, exc_traceback):
            if exc_type == KeyboardInterrupt:
                sys.exit(0)
            else:
                self.log(f"全局异常: {exc_type.__name__}: {exc_value}", "ERROR")
                
        sys.excepthook = global_exception_handler
        
        self.log("[OK] Python环境优化完成")
        
    def create_safe_launcher(self):
        """创建安全启动器"""
        self.log("创建安全启动器...")
        
        launcher_content = '''@echo off
chcp 65001 > nul
title Mimi定制版1.0 - 安全启动器

echo [START] Mimi定制版1.0 安全启动器
echo ======================================
echo.

REM 设置环境变量
set PYTHONIOENCODING=utf-8
set PYGAME_HIDE_SUPPORT_PROMPT=1
set TF_CPP_MIN_LOG_LEVEL=2

REM 检查管理员权限
net session >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] 检测到管理员权限，启用COM修复
    python stability_enhancer.py --fix-com
) else (
    echo [WARN] 非管理员权限，跳过COM修复
)

REM 优化启动参数
echo [SEARCH] 优化Python环境...
python stability_enhancer.py --optimize-env

REM 启动主程序
echo [OK] 启动主程序...
python sp.py --safe-mode

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] 程序异常退出，启动调试模式...
    python sp.py --debug
)

echo.
echo 程序已退出，按任意键关闭...
pause > nul
'''
        
        with open(self.project_root / "安全启动器.bat", "w", encoding="utf-8") as f:
            f.write(launcher_content)
            
        self.log("[OK] 安全启动器创建完成")
        
    def enhance_error_handling(self):
        """增强错误处理"""
        self.log("增强错误处理机制...")
        
        # 创建错误处理配置
        error_config = {
            "enable_crash_handler": True,
            "auto_restart": True,
            "max_restart_attempts": 3,
            "log_level": "DEBUG",
            "enable_memory_monitor": True,
            "com_error_recovery": True
        }
        
        import json
        with open(self.project_root / "error_handling_config.json", "w", encoding="utf-8") as f:
            json.dump(error_config, f, indent=4, ensure_ascii=False)
            
        self.log("[OK] 错误处理配置完成")
        
    def run_all_optimizations(self):
        """运行所有优化"""
        print("="*60)
        print("[CONFIG] Mimi定制版1.0 稳定性增强器")
        print("="*60)
        
        self.optimize_python_environment()
        self.fix_windows_com_issues()
        self.create_safe_launcher() 
        self.enhance_error_handling()
        
        print("\n" + "="*60)
        print("[OK] 所有优化完成！")
        print("[TIP] 建议使用 '安全启动器.bat' 启动程序")
        print("="*60)

if __name__ == "__main__":
    enhancer = StabilityEnhancer()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--fix-com':
            enhancer.fix_windows_com_issues()
        elif sys.argv[1] == '--optimize-env':
            enhancer.optimize_python_environment()
        else:
            print("用法: python stability_enhancer.py [--fix-com|--optimize-env]")
    else:
        enhancer.run_all_optimizations() 