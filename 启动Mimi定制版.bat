@echo off
chcp 65001 >nul
echo ========================================
echo    Mimi定制版1.0 启动器
echo ========================================
echo.

if exist "dist\sp.exe" (
    echo 🚀 启动Mimi定制版...
    start "" "dist\sp.exe"
) else (
    echo ❌ 未找到主程序文件: dist\sp.exe
    echo 💡 请先运行PyInstaller打包程序
    pause
) 