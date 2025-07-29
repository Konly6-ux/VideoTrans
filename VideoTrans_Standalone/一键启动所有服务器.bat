@echo off
chcp 65001 >nul 2>&1

echo ========================================
echo  VideoTrans 服务器集群启动器 v3.0
echo ========================================
echo.
echo [INFO] 正在启动VideoTrans服务器...
echo.

:: 设置工作目录
cd /d "%~dp0"

:: 检查Python是否可用
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 发现系统Python环境
    set "PYTHON_CMD=python"
    goto :check_servers
)

:: 检查python3是否可用
python3 --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 发现系统Python3环境
    set "PYTHON_CMD=python3"
    goto :check_servers
)

:: 检查py命令是否可用
py --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 发现Python启动器
    set "PYTHON_CMD=py"
    goto :check_servers
)

echo [ERROR] 未找到Python环境！
echo [TIP] 请先运行 "启动主程序.bat" 安装Python环境
echo.
pause
exit /b 1

:check_servers
echo [CHECK] 正在检查服务器文件...

:: 检查更新服务器
if exist "update_server.py" (
    echo [OK] 找到更新服务器文件
    set "HAS_UPDATE_SERVER=1"
) else (
    echo [WARN] 未找到更新服务器文件
    set "HAS_UPDATE_SERVER=0"
)

:: 检查授权服务器
if exist "deployment\server\app_local.py" (
    echo [OK] 找到授权服务器文件
    set "HAS_AUTH_SERVER=1"
) else (
    echo [WARN] 未找到授权服务器文件
    set "HAS_AUTH_SERVER=0"
)

echo.

:: 启动更新服务器
if %HAS_UPDATE_SERVER% equ 1 (
    echo [START] 启动更新服务器 (端口: 8080)...
    start "VideoTrans-更新服务器" cmd /c "%PYTHON_CMD% update_server.py"
    timeout /t 2 /nobreak >nul
    echo [OK] 更新服务器已启动
) else (
    echo [SKIP] 跳过更新服务器启动
)

:: 启动授权服务器
if %HAS_AUTH_SERVER% equ 1 (
    echo [START] 启动授权服务器 (端口: 5000)...
    start "VideoTrans-授权服务器" cmd /c "%PYTHON_CMD% deployment\server\app_local.py"
    timeout /t 2 /nobreak >nul
    echo [OK] 授权服务器已启动
) else (
    echo [SKIP] 跳过授权服务器启动
)

echo.
echo [WAIT] 等待服务器初始化...
timeout /t 3 /nobreak >nul

echo ========================================
echo [COMPLETE] 服务器启动完成！
echo ========================================
echo.
echo [INFO] 服务器信息:
if %HAS_UPDATE_SERVER% equ 1 (
    echo   - 更新服务器: http://localhost:8080
)
if %HAS_AUTH_SERVER% equ 1 (
    echo   - 授权服务器: http://localhost:5000
)
echo.
echo [TIPS] 使用提示:
echo   1. 现在可以运行 "启动主程序.bat" 来启动主程序
echo   2. 服务器在后台运行，关闭对应窗口可停止服务器
echo   3. 如果服务器连接失败，程序会自动使用离线模式
echo.
echo [INFO] 按任意键关闭此窗口...
pause >nul