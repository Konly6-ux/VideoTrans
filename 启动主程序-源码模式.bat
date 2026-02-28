@echo off
chcp 65001 >nul
title VideoTrans 主程序启动器（源码模式）
color 0B

echo ========================================
echo    VideoTrans 主程序启动器
echo    源码部署模式
echo ========================================
echo.

:: 检查 Python
echo [检查] 正在查找 Python...
set PYTHON_EXE=
for %%p in (python.exe python3.exe py.exe) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_EXE=%%p
        goto :found_python
    )
)

:: 检查常见安装路径
for %%d in (
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
    "C:\Python39\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
) do (
    if exist %%d (
        set PYTHON_EXE=%%d
        goto :found_python
    )
)

echo [错误] 未找到 Python！
echo.
echo [解决方案]
echo 1. 安装 Python 3.8 或更高版本
echo 2. 下载地址: https://www.python.org/downloads/
echo 3. 安装时勾选 "Add Python to PATH"
echo.
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

:: 检查主程序文件
echo [检查] 正在检查主程序文件...
if not exist "sp.py" (
    echo [错误] 未找到主程序文件 sp.py
    echo [提示] 请确保在项目根目录运行此脚本
    pause
    exit /b 1
)
echo [成功] 找到主程序文件
echo.

:: 检查依赖
echo [检查] 正在检查关键依赖...
%PYTHON_EXE% -c "import PySide6" >nul 2>&1
if %errorlevel% neq 0 (
    echo [警告] PySide6 未安装
    echo [提示] 正在安装依赖，请稍候...
    %PYTHON_EXE% -m pip install -r requirements.txt
)

%PYTHON_EXE% -c "import edge_tts" >nul 2>&1
if %errorlevel% neq 0 (
    echo [警告] edge-tts 未安装
    echo [提示] 请运行 "自动检测并更新EdgeTTS.bat" 安装
    echo.
    choice /C YN /M "是否现在安装 edge-tts"
    if !errorlevel! equ 1 (
        call "自动检测并更新EdgeTTS.bat"
    )
)

echo [成功] 依赖检查完成
echo.

:: 启动主程序
echo ========================================
echo    正在启动主程序...
echo ========================================
echo.

%PYTHON_EXE% sp.py

:: 检查退出代码
if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo    程序异常退出
    echo ========================================
    echo.
    echo [错误代码] %errorlevel%
    echo.
    echo [常见问题]
    echo 1. 依赖缺失 - 运行 "pip install -r requirements.txt"
    echo 2. edge-tts 不可用 - 运行 "自动检测并更新EdgeTTS.bat"
    echo 3. CUDA 问题 - 检查显卡驱动
    echo.
    pause
) else (
    echo.
    echo ========================================
    echo    程序正常退出
    echo ========================================
)

exit /b %errorlevel%
