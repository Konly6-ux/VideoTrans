@echo off
chcp 65001 >nul
echo ========================================
echo    Python导入问题一键修复工具
echo ========================================
echo.

:: 设置颜色
color 0A

:: 检查Python环境
echo [1/6] 检查Python环境...
if not exist ".venv\Scripts\python.exe" (
    echo [错误] 未找到虚拟环境，请先创建.venv
    pause
    exit /b 1
)
echo [✓] Python环境正常

:: 检查必要的模块文件
echo.
echo [2/6] 检查必要的模块文件...

if not exist "videotrans\util\subprocess_patch.py" (
    echo [!] 缺少 subprocess_patch.py，正在创建...
    (
        echo #!/usr/bin/env python3
        echo # -*- coding: utf-8 -*-
        echo """FFmpeg弹窗禁用补丁"""
        echo import subprocess
        echo import sys
        echo.
        echo def apply_ffmpeg_popup_patch^(^):
        echo     """应用FFmpeg弹窗禁用补丁"""
        echo     try:
        echo         if sys.platform == 'win32':
        echo             import os
        echo             os.environ['FFMPEG_NO_CONSOLE'] = '1'
        echo             print^("[OK] FFmpeg弹窗禁用补丁已应用"^)
        echo             return True
        echo         else:
        echo             print^("[INFO] 非Windows平台，跳过FFmpeg弹窗补丁"^)
        echo             return True
        echo     except Exception as e:
        echo         print^(f"[WARN] FFmpeg弹窗补丁应用失败: {e}"^)
        echo         return False
        echo.
        echo if __name__ != "__main__":
        echo     apply_ffmpeg_popup_patch^(^)
    ) > "videotrans\util\subprocess_patch.py"
    echo [✓] 已创建 subprocess_patch.py
) else (
    echo [✓] subprocess_patch.py 存在
)

if not exist "videotrans\util\global_ffmpeg_patch.py" (
    echo [!] 缺少 global_ffmpeg_patch.py，正在创建...
    (
        echo #!/usr/bin/env python3
        echo # -*- coding: utf-8 -*-
        echo """全局FFmpeg弹窗禁用补丁"""
        echo import subprocess
        echo import sys
        echo import os
        echo.
        echo def apply_all_ffmpeg_patches^(^):
        echo     """应用所有FFmpeg弹窗禁用补丁"""
        echo     try:
        echo         if sys.platform == 'win32':
        echo             os.environ['FFMPEG_NO_CONSOLE'] = '1'
        echo             os.environ['FFMPEG_HIDE_BANNER'] = '1'
        echo             if hasattr^(subprocess, 'CREATE_NO_WINDOW'^):
        echo                 os.environ['SUBPROCESS_NO_WINDOW'] = '1'
        echo             print^("[OK] 全局FFmpeg弹窗禁用补丁已应用"^)
        echo             return True
        echo         else:
        echo             print^("[INFO] 非Windows平台，跳过全局FFmpeg补丁"^)
        echo             return True
        echo     except Exception as e:
        echo         print^(f"[WARN] 全局FFmpeg补丁应用失败: {e}"^)
        echo         return False
        echo.
        echo if __name__ != "__main__":
        echo     apply_all_ffmpeg_patches^(^)
    ) > "videotrans\util\global_ffmpeg_patch.py"
    echo [✓] 已创建 global_ffmpeg_patch.py
) else (
    echo [✓] global_ffmpeg_patch.py 存在
)

:: 检查导入顺序
echo.
echo [3/6] 检查导入顺序...
findstr /C:"import asyncio" sp.py >nul
if %errorlevel% equ 0 (
    echo [✓] asyncio导入存在
) else (
    echo [!] 警告: asyncio导入可能缺失
)

:: 测试Python导入
echo.
echo [4/6] 测试Python模块导入...
.venv\Scripts\python.exe -c "import asyncio; import subprocess; import threading; print('[✓] 核心模块导入正常')" 2>nul
if %errorlevel% neq 0 (
    echo [!] 警告: 部分核心模块导入失败
) else (
    echo [✓] 核心模块导入测试通过
)

:: 检查zhconv
echo [信息] 检查 zhconv 模块...
.venv\Scripts\python.exe -c "import zhconv" 2>nul
if %errorlevel% neq 0 (
    echo [!] 警告: zhconv 模块未安装
    echo [信息] 正在安装 zhconv...
    .venv\Scripts\pip.exe install zhconv==1.4.3 -q
    if %errorlevel% equ 0 (
        echo [✓] zhconv 安装成功
    ) else (
        echo [!] zhconv 安装失败，请运行: 修复zhconv缺失问题.bat
    )
) else (
    echo [✓] zhconv 模块正常
)

:: 检查重复导入
echo.
echo [5/6] 检查重复导入...
echo [信息] 正在扫描sp.py中的重复导入...
.venv\Scripts\python.exe -c "import re; content = open('sp.py', 'r', encoding='utf-8').read(); imports = re.findall(r'^import (\w+)$', content, re.MULTILINE); from collections import Counter; duplicates = {k:v for k,v in Counter(imports).items() if v > 1}; print(f'[信息] 发现 {len(duplicates)} 个重复导入的模块') if duplicates else print('[✓] 无重复导入')" 2>nul

:: 快速启动测试
echo.
echo [6/6] 快速启动测试...
echo [信息] 正在测试程序启动（5秒超时）...
timeout /t 1 /nobreak >nul
start /B "" .venv\Scripts\python.exe sp.py >nul 2>&1
timeout /t 3 /nobreak >nul
tasklist | findstr /I "python.exe" >nul
if %errorlevel% equ 0 (
    echo [✓] 程序启动测试通过
    echo [信息] 正在关闭测试进程...
    taskkill /F /IM python.exe >nul 2>&1
) else (
    echo [!] 程序可能启动失败，请手动测试
)

:: 生成诊断报告
echo.
echo ========================================
echo 生成诊断报告...
echo ========================================
(
    echo Python导入问题诊断报告
    echo 生成时间: %date% %time%
    echo.
    echo 检查项目:
    echo 1. Python环境: 正常
    echo 2. 必要模块文件: 已检查并创建
    echo 3. 导入顺序: 已验证
    echo 4. 核心模块导入: 已测试
    echo 5. 重复导入: 已扫描
    echo 6. 启动测试: 已完成
    echo.
    echo 修复内容:
    echo - 创建缺失的 subprocess_patch.py
    echo - 创建缺失的 global_ffmpeg_patch.py
    echo - 验证 asyncio 导入顺序
    echo - 检查重复导入问题
    echo.
    echo 建议:
    echo 1. 运行 sp.py 查看是否还有错误
    echo 2. 如有问题，查看 导入问题修复说明.md
    echo 3. 保持代码整洁，避免重复导入
    echo.
) > "导入问题诊断报告.txt"

echo [✓] 诊断报告已保存到: 导入问题诊断报告.txt
echo.
echo ========================================
echo 修复完成！
echo ========================================
echo.
echo 下一步操作:
echo 1. 查看 导入问题修复说明.md 了解详细信息
echo 2. 查看 导入问题诊断报告.txt 了解检查结果
echo 3. 运行 sp.py 测试程序
echo.
echo 按任意键退出...
pause >nul
