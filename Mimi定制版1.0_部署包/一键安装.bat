@echo off
chcp 65001 >nul
echo.
echo ========================================
echo    Mimi定制版1.0 一键安装程序
echo ========================================
echo.

echo 🔍 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装，请先安装Python 3.8+
    echo 💡 下载地址: https://python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python环境检测通过
echo.

echo 📦 安装程序依赖...
python -m pip install --upgrade pip
python -m pip install -r requirements_deployment.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn

echo.
echo 🔧 运行系统检查和修复...
python quick_fix.py --force

echo.
echo 🎉 安装完成！
echo.
echo 💡 使用方法:
echo    1. 双击 启动程序.bat 运行程序
echo    2. 或者在命令行运行: python sp.py
echo.
pause
