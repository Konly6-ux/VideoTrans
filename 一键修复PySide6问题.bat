@echo off
chcp 65001 >nul
title PySide6 DLL问题一键修复工具

echo.
echo ========================================
echo    VideoTrans PySide6 DLL问题修复工具
echo ========================================
echo.
echo 此工具将解决"找不到指定的模块"错误
echo.

echo 正在启动修复脚本...
python quick_pyside6_fix.py

echo.
echo 修复完成！按任意键退出...
pause >nul
