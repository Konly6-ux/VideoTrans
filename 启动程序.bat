@echo off
chcp 65001 >nul
title VideoTrans 主程序
color 0B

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
:: 启动主程序
"%PYTHON_EXE%" sp.py
pause
