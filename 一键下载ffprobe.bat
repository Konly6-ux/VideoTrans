@echo off
chcp 65001 >nul
echo ========================================
echo    一键下载并安装 FFprobe
echo ========================================
echo.

color 0E

:: 检查Python环境
if not exist ".venv\Scripts\python.exe" (
    echo [错误] 未找到虚拟环境
    echo [建议] 请先创建虚拟环境
    pause
    exit /b 1
)

:: 运行Python下载脚本
.venv\Scripts\python.exe 快速下载ffprobe.py

if %errorlevel% equ 0 (
    echo.
    echo [✓] 安装成功！
) else (
    echo.
    echo [!] 安装过程中出现问题
    echo [建议] 请查看上面的错误信息
)

pause
