@echo off
chcp 65001 >nul 2>&1

echo ========================================
echo VideoTrans 管理工具服务器启动器 v3.0
echo ========================================
echo.
echo [INFO] 正在启动管理工具服务器...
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
echo [TIP] 请先运行 "启动管理工具.bat" 安装Python环境
echo.
pause
exit /b 1

:check_servers
echo [CHECK] 正在检查服务器文件...

:: 检查授权服务器
if exist "deployment\server\app_local.py" (
    echo [OK] 找到授权服务器文件
    set "HAS_AUTH_SERVER=1"
) else (
    echo [WARN] 未找到授权服务器文件，将使用直接数据库访问模式
    set "HAS_AUTH_SERVER=0"
    
    :: 确保数据库目录存在
    if not exist "deployment\server" mkdir "deployment\server"
    
    :: 创建空数据库文件（如果不存在）
    if not exist "deployment\server\videotrans_local.db" (
        echo [INFO] 创建空数据库文件...
        copy nul "deployment\server\videotrans_local.db" >nul
        echo [OK] 数据库文件已创建
    )
)

echo.

:: 启动授权服务器
if %HAS_AUTH_SERVER% equ 1 (
    echo [START] 启动授权服务器 (端口: 5000)...
    start "VideoTrans-授权服务器" cmd /c "%PYTHON_CMD% deployment\server\app_local.py"
    timeout /t 2 /nobreak >nul
    echo [OK] 授权服务器已启动
) else (
    echo [SKIP] 跳过授权服务器启动，将使用直接数据库访问模式
)

echo.
echo [WAIT] 等待服务器初始化...
timeout /t 3 /nobreak >nul

echo ========================================
echo [COMPLETE] 服务器启动完成！
echo ========================================
echo.
echo [INFO] 服务器信息:
if %HAS_AUTH_SERVER% equ 1 (
    echo   - 授权服务器: http://localhost:5000
) else (
    echo   - 授权服务器: 未启动（使用直接数据库访问模式）
)
echo.
echo [TIPS] 使用提示:
echo   1. 现在可以运行 "启动管理工具.bat" 来启动管理工具
echo   2. 服务器在后台运行，关闭对应窗口可停止服务器
echo   3. 如果服务器连接失败，管理工具会自动使用直接数据库访问模式
echo   4. 管理员密码: 42068654891
echo.
echo [INFO] 按任意键关闭此窗口...
pause >nul