@echo off
chcp 65001 >nul
echo ========================================
echo    VideoTrans 本地授权服务器启动器
echo ========================================
echo.
echo 正在启动本地授权服务器...
echo.

cd /d "%~dp0"

REM 检查Python是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 错误: 未找到Python环境
    echo 请确保已安装Python并添加到系统PATH中
    pause
    exit /b 1
)

REM 检查服务器脚本是否存在
if not exist "deployment\server\app_local.py" (
    echo [ERROR] 错误: 未找到授权服务器脚本
    echo 请确保 deployment\server\app_local.py 文件存在
    pause
    exit /b 1
)

echo [OK] 环境检查通过
echo.
echo [START] 启动授权服务器...
echo.
echo 服务器将在以下地址运行:
echo   - http://localhost:5000
echo   - http://127.0.0.1:5000
echo.
echo [TIP] 提示: 服务器启动后，您可以运行 VideoTrans_Admin.exe 进行管理
echo [TIP] 提示: 按 Ctrl+C 可以停止服务器
echo.
echo ========================================
echo.

REM 启动服务器
python deployment\server\app_local.py

echo.
echo 服务器已停止
pause