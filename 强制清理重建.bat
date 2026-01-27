@echo off
chcp 65001 >nul
echo ========================================
echo 强制清理并重建
echo ========================================
echo.

echo [1/5] 删除 build 目录...
if exist build (
    rmdir /s /q build
    echo ✅ build 目录已删除
) else (
    echo ℹ️ build 目录不存在
)

echo.
echo [2/5] 删除 dist 目录...
if exist dist (
    rmdir /s /q dist
    echo ✅ dist 目录已删除
) else (
    echo ℹ️ dist 目录不存在
)

echo.
echo [3/5] 删除所有 __pycache__ 目录...
for /d /r %%i in (__pycache__) do (
    if exist "%%i" (
        rmdir /s /q "%%i"
        echo ✅ 已删除: %%i
    )
)

echo.
echo [4/5] 删除所有 .pyc 文件...
del /s /q *.pyc 2>nul
echo ✅ .pyc 文件已删除

echo.
echo [5/5] 开始重新构建...
python 完全自动构建脚本.py

echo.
echo ========================================
echo 构建完成
echo ========================================
pause
