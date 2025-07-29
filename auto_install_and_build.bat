@echo off
title Mimi定制版 - 自动安装和构建系统
color 0A
echo.
echo ================================================================================
echo                        Mimi定制版 - 自动安装和构建系统
echo ================================================================================
echo.
echo 本脚本将自动完成以下操作：
echo 1. 检查和安装Python环境
echo 2. 安装所有必要的依赖包
echo 3. 扫描项目依赖关系
echo 4. 构建完整的可执行文件
echo 5. 创建用户安装包
echo.
echo 请确保：
echo - 您的电脑已连接到互联网
echo - 您有管理员权限（如需要）
echo - 磁盘空间至少有5GB可用
echo.
pause
echo.

REM 设置编码为UTF-8
chcp 65001 >nul

REM 检查Python环境
echo [1/7] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 未检测到Python，请先安装Python 3.8或更高版本
    echo 下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)

python -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python版本过低，需要3.8或更高版本
    pause
    exit /b 1
)

echo [OK] Python环境检查通过

REM 升级pip和安装构建工具
echo.
echo [2/7] 升级pip和安装构建工具...
python -m pip install --upgrade pip
python -m pip install wheel setuptools
python -m pip install pyinstaller==6.9.0

REM 检查必要文件
echo.
echo [3/7] 检查项目文件...
if not exist "sp.py" (
    echo [ERROR] 未找到主程序文件 sp.py
    pause
    exit /b 1
)

if not exist "videotrans" (
    echo [ERROR] 未找到 videotrans 目录
    pause
    exit /b 1
)

if not exist "requirements_deployment.txt" (
    echo [ERROR] 未找到依赖文件 requirements_deployment.txt
    pause
    exit /b 1
)

echo [OK] 项目文件检查通过

REM 安装项目依赖
echo.
echo [4/7] 安装项目依赖（这可能需要几分钟）...
echo 正在安装依赖包，请耐心等待...
python -m pip install -r requirements_deployment.txt
if errorlevel 1 (
    echo [WARN] 部分依赖安装可能失败，但会继续构建过程
    echo 如果构建失败，请检查网络连接并重试
)

echo [OK] 依赖安装完成

REM 运行依赖扫描
echo.
echo [5/7] 扫描项目依赖...
python auto_dependency_scanner.py
if errorlevel 1 (
    echo [WARN] 依赖扫描出现警告，使用默认配置继续
)

echo [OK] 依赖扫描完成

REM 运行完整构建
echo.
echo [6/7] 开始构建可执行文件（这可能需要10-30分钟）...
echo 构建过程中请勿关闭此窗口...
python ultimate_build_solution.py
if errorlevel 1 (
    echo [ERROR] 构建失败！
    echo 请检查错误信息并重试
    pause
    exit /b 1
)

echo [OK] 构建完成

REM 验证构建结果
echo.
echo [7/7] 验证构建结果...
if exist "Mimi定制版_安装包\Mimi定制版.exe" (
    echo [OK] 可执行文件创建成功
) else (
    echo [ERROR] 未找到可执行文件
    pause
    exit /b 1
)

if exist "Mimi定制版_安装包\启动Mimi定制版.bat" (
    echo [OK] 启动脚本创建成功
) else (
    echo [ERROR] 未找到启动脚本
)

echo.
echo ================================================================================
echo                                构建成功完成！
echo ================================================================================
echo.
echo 📁 安装包位置：%cd%\Mimi定制版_安装包
echo.
echo 📋 接下来您可以：
echo 1. 进入"Mimi定制版_安装包"目录
echo 2. 双击"启动Mimi定制版.bat"测试程序
echo 3. 如果运行正常，可以将整个安装包目录分发给用户
echo.
echo [TIP] 提示：
echo - 用户只需要解压安装包，无需安装Python或其他依赖
echo - 首次运行可能需要管理员权限
echo - 如遇问题，请查看logs目录中的日志文件
echo.

REM 询问是否立即测试
choice /c yn /m "是否立即测试构建的程序 (Y/N)"
if errorlevel 2 goto end
if errorlevel 1 goto test

:test
echo.
echo 正在启动测试程序...
cd "Mimi定制版_安装包"
start "Mimi定制版测试" "启动Mimi定制版.bat"
cd ..

:end
echo.
echo 构建脚本执行完成！
echo 感谢使用Mimi定制版自动构建系统！
pause 