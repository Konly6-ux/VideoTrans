@echo off
REM 1. 清理旧的dist和build目录
rmdir /s /q dist
rmdir /s /q build

REM 2. 打包主程序（sp.py为入口）
pyinstaller --noconfirm --clean --onefile --icon=icon.ico ^
 --add-data "mimi_custom;mimi_custom" ^
 --add-data "videotrans;videotrans" ^
 --add-data "ffmpeg;ffmpeg" ^
 --add-data "docs;docs" ^
 --add-data "logs;logs" ^
 --add-data "cache;cache" ^
 --add-data "output;output" ^
 sp.py

REM 3. 打包完成提示
echo 打包完成，dist目录下生成exe文件，build和dist目录未删除
pause 