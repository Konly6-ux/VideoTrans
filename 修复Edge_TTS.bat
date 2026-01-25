@echo off
chcp 65001 >nul
echo ========================================
echo    Edge TTS 一键修复工具
echo ========================================
echo.

echo [1/3] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

echo [2/3] 卸载当前 edge-tts 版本...
pip uninstall edge-tts -y >nul 2>&1

echo [3/3] 安装稳定版本 edge-tts==6.1.19...
pip install edge-tts==6.1.19 -i https://pypi.tuna.tsinghua.edu.cn/simple --quiet

if errorlevel 1 (
    echo [错误] 安装失败，请检查网络连接
    pause
    exit /b 1
)

echo.
echo ========================================
echo    修复完成！
echo    已安装 edge-tts 6.1.19 稳定版本
echo ========================================
echo.
pause
