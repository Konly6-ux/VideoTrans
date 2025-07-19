@echo off
chcp 65001 >nul
title Mimi定制版 - 执行打包修复版

echo ========================================
echo   Mimi定制版视频翻译程序 - 执行打包修复版
echo ========================================
echo.

REM 设置编码环境变量
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo 🚀 开始执行修复版打包脚本...
echo.

REM 执行Python打包脚本
python "完整打包修复版.py"

echo.
echo 打包过程已完成
pause 