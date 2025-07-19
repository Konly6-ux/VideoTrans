@echo off
chcp 65001 > nul
title Mimi定制版 - 执行完整打包
echo ========================================
echo    Mimi定制版视频翻译程序 - 完整打包
echo ========================================
echo.

echo 🚀 开始执行完整打包脚本...
python 完整重新打包.py

echo.
echo 📋 打包完成！请查看dist目录
pause 