@echo off
chcp 65001 >nul
echo ========================================
echo Edge TTS 自动更新功能一键测试
echo ========================================
echo.

echo [步骤 1/2] 安装旧版本 edge-tts (6.1.19)...
echo.
python install_old_edge_tts.py
if errorlevel 1 (
    echo.
    echo ❌ 安装旧版本失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo.

echo [步骤 2/2] 测试自动更新功能...
echo.
python test_auto_update_full.py
if errorlevel 1 (
    echo.
    echo ❌ 自动更新测试失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ 测试完成
echo ========================================
echo.
pause
