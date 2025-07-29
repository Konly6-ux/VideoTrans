@echo off
chcp 65001 >nul 2>&1

echo ========================================
echo   VideoTrans 管理工具启动器 v3.0
echo ========================================
echo.
echo [INFO] 正在启动VideoTrans管理工具...
echo.

:: 设置工作目录
cd /d "%~dp0"

:: 检查Python是否可用
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 发现系统Python环境
    set "PYTHON_CMD=python"
    goto :install_deps
)

:: 检查python3是否可用
python3 --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 发现系统Python3环境
    set "PYTHON_CMD=python3"
    goto :install_deps
)

:: 检查py命令是否可用
py --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] 发现Python启动器
    set "PYTHON_CMD=py"
    goto :install_deps
)

echo [ERROR] 未找到Python环境！
echo.
echo [SOLUTION] 请选择以下解决方案之一：
echo   1. 从 https://www.python.org/downloads/ 下载并安装Python 3.11+
echo   2. 从Microsoft Store安装Python
echo   3. 使用Anaconda或Miniconda
echo.
echo [TIP] 安装Python时请勾选"Add Python to PATH"选项
echo.
pause
exit /b 1

:install_deps
echo [INSTALL] 正在安装必要的依赖包...
echo.

:: 升级pip
echo [STEP 1/3] 升级pip...
%PYTHON_CMD% -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn

:: 安装核心依赖
echo [STEP 2/3] 安装核心依赖包...
%PYTHON_CMD% -m pip install PyQt5 flask sqlalchemy requests -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn

:: 安装其他依赖
echo [STEP 3/3] 安装其他依赖包...
%PYTHON_CMD% -m pip install numpy pandas openpyxl psutil pillow markdown pyyaml jsonschema -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn

echo.
echo [OK] 依赖包安装完成
echo.

:start_program
echo ========================================
echo [START] 启动VideoTrans管理工具
echo ========================================
echo.
echo [INFO] 管理员密码: 42068654891
echo.

:: 检查主程序文件
if not exist "admin_tools_gui.py" (
    echo [ERROR] 未找到管理工具文件 admin_tools_gui.py
    echo [TIP] 请确保在正确的目录中运行此脚本
    pause
    exit /b 1
)

:: 启动管理工具
echo [INFO] 正在启动管理工具，请稍候...
echo.
%PYTHON_CMD% admin_tools_gui.py

:: 检查退出状态
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] 程序异常退出，错误代码: %errorlevel%
    echo.
    pause
    exit /b %errorlevel%
)

echo.
echo [INFO] 程序已正常退出
echo [INFO] 按任意键关闭此窗口...
pause >nul
exit /b 0