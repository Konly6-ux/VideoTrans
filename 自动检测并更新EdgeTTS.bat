@echo off
chcp 65001 >nul
title Edge TTS 自动检测和更新工具
color 0A

echo ========================================
echo    Edge TTS 自动检测和更新工具
echo ========================================
echo.

:: 检查是否以管理员权限运行
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [警告] 未以管理员权限运行
    echo [提示] 建议右键选择"以管理员身份运行"以获得最佳效果
    echo.
    pause
)

:: 查找 Python 可执行文件
echo [步骤 1/4] 正在查找 Python...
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
    "%LOCALAPPDATA%\Programs\Python\Python39\python.exe"
) do (
    if exist %%d (
        set PYTHON_EXE=%%d
        goto :found_python
    )
)

echo [错误] 未找到 Python！
echo [提示] 请确保已安装 Python 3.8 或更高版本
echo [提示] 下载地址: https://www.python.org/downloads/
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

:: 检查 edge-tts 是否已安装
echo [步骤 2/4] 检查 edge-tts 状态...
%PYTHON_EXE% -c "import edge_tts; print('[成功] edge-tts 已安装，版本:', edge_tts.__version__)" 2>nul
if %errorlevel% equ 0 (
    echo.
    echo [步骤 3/4] 测试 edge-tts 功能...
    %PYTHON_EXE% -c "import asyncio; import edge_tts; asyncio.run(edge_tts.list_voices())" >nul 2>&1
    if !errorlevel! equ 0 (
        echo [成功] edge-tts 功能正常
        echo.
        echo [步骤 4/4] 检查是否有更新...
        %PYTHON_EXE% -m pip install --upgrade edge-tts
        echo.
        echo ========================================
        echo    edge-tts 已是最新版本
        echo ========================================
    ) else (
        echo [警告] edge-tts 功能异常，正在重新安装...
        goto :install_edge_tts
    )
) else (
    echo [提示] edge-tts 未安装
    goto :install_edge_tts
)

echo.
echo 按任意键退出...
pause >nul
exit /b 0

:install_edge_tts
echo.
echo [步骤 3/4] 正在安装 edge-tts...
echo [提示] 这可能需要几分钟，请耐心等待...
echo.

:: 尝试安装 edge-tts
%PYTHON_EXE% -m pip install --upgrade pip >nul 2>&1
%PYTHON_EXE% -m pip install edge-tts

if %errorlevel% equ 0 (
    echo.
    echo [步骤 4/4] 验证安装...
    %PYTHON_EXE% -c "import edge_tts; print('[成功] edge-tts 安装成功，版本:', edge_tts.__version__)"
    
    :: 测试功能
    %PYTHON_EXE% -c "import asyncio; import edge_tts; asyncio.run(edge_tts.list_voices())" >nul 2>&1
    if !errorlevel! equ 0 (
        echo [成功] edge-tts 功能测试通过
        echo.
        echo ========================================
        echo    edge-tts 安装完成
        echo ========================================
    ) else (
        echo [警告] edge-tts 功能测试失败
        echo [提示] 可能需要检查网络连接或防火墙设置
    )
) else (
    echo.
    echo [错误] edge-tts 安装失败
    echo [提示] 可能的原因:
    echo   1. 网络连接问题
    echo   2. pip 配置问题
    echo   3. 权限不足
    echo.
    echo [建议] 尝试以下命令手动安装:
    echo   %PYTHON_EXE% -m pip install edge-tts
)

echo.
echo 按任意键退出...
pause >nul
exit /b 0
