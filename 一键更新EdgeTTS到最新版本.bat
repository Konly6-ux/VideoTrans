@echo off
chcp 65001 >nul
echo ========================================
echo Edge TTS 一键更新工具
echo ========================================
echo.
echo [信息] 正在更新 Edge TTS 到最新稳定版本 7.2.7...
echo.

python -m pip install edge-tts==7.2.7 -i https://pypi.tuna.tsinghua.edu.cn/simple --upgrade

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo [成功] Edge TTS 已更新到 7.2.7 版本
    echo ========================================
    echo.
    echo [测试] 正在测试 Edge TTS 是否可用...
    python test_edge_tts_now.py
) else (
    echo.
    echo ========================================
    echo [失败] Edge TTS 更新失败
    echo ========================================
    echo.
    echo 请检查网络连接或手动运行以下命令：
    echo python -m pip install edge-tts==7.2.7 --upgrade
)

echo.
pause
