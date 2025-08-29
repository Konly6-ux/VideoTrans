@echo off
chcp 65001 >nul
title PySide6修复验证测试

echo.
echo ========================================
echo    PySide6修复验证测试工具
echo ========================================
echo.
echo 此工具将验证PySide6修复是否成功
echo.

echo 正在启动测试脚本...
python test_pyside6_fix.py

echo.
echo 测试完成！按任意键退出...
pause >nul
