@echo off
chcp 65001 >nul
title VideoTrans 安装依赖
color 0E

echo ========================================
echo    VideoTrans 依赖安装
echo ========================================
echo.

:: 查找 Python
set PYTHON_EXE=
for %%p in (python.exe python3.exe py.exe) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_EXE=%%p
        goto :found_python
    )
)

echo [错误] 未找到 Python！
echo.
echo 请先安装 Python 3.8+ 并添加到 PATH
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
"%PYTHON_EXE%" --version
echo.

:: 运行安装脚本
if exist "最终依赖安装器.py" (
    echo [运行] 最终依赖安装器.py
    "%PYTHON_EXE%" 最终依赖安装器.py
) else (
    echo [运行] pip install -r requirements.txt
    "%PYTHON_EXE%" -m pip install -r requirements.txt
    pause
)
