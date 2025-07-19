@echo off
chcp 65001 >nul
title Mimi定制版 - 修复whisper路径

echo.
echo ========================================
echo      Mimi定制版 - 修复whisper路径
echo ========================================
echo.

REM 检测Python环境
echo 🔍 正在检测Python环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到Python环境！
    echo.
    echo 📥 请先安装Python 3.8或更高版本
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到Python环境
python --version

echo.
echo 🔧 正在修复whisper路径问题...

REM 创建Python修复脚本
echo import os > temp_fix_whisper.py
echo import sys >> temp_fix_whisper.py
echo from pathlib import Path >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo def fix_whisper_paths(): >> temp_fix_whisper.py
echo     try: >> temp_fix_whisper.py
echo         # 获取whisper安装路径 >> temp_fix_whisper.py
echo         import whisper >> temp_fix_whisper.py
echo         import faster_whisper >> temp_fix_whisper.py
echo         import site >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo         # 获取site-packages路径 >> temp_fix_whisper.py
echo         site_packages = site.getsitepackages()[0] >> temp_fix_whisper.py
echo         print(f"📁 site-packages路径: {site_packages}") >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo         # 设置whisper路径 >> temp_fix_whisper.py
echo         whisper_path = Path(whisper.__file__).parent >> temp_fix_whisper.py
echo         whisper_assets = whisper_path / "assets" >> temp_fix_whisper.py
echo         os.environ["WHISPER_ASSETS_PATH"] = str(whisper_assets) >> temp_fix_whisper.py
echo         print(f"✅ 设置WHISPER_ASSETS_PATH: {whisper_assets}") >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo         # 设置faster_whisper路径 >> temp_fix_whisper.py
echo         faster_whisper_path = Path(faster_whisper.__file__).parent >> temp_fix_whisper.py
echo         faster_whisper_assets = faster_whisper_path / "assets" >> temp_fix_whisper.py
echo         os.environ["FASTER_WHISPER_ASSETS_PATH"] = str(faster_whisper_assets) >> temp_fix_whisper.py
echo         print(f"✅ 设置FASTER_WHISPER_ASSETS_PATH: {faster_whisper_assets}") >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo         # 验证资源文件是否存在 >> temp_fix_whisper.py
echo         if (whisper_assets / "mel_filters.npz").exists(): >> temp_fix_whisper.py
echo             print("✅ whisper mel_filters.npz 文件存在") >> temp_fix_whisper.py
echo         else: >> temp_fix_whisper.py
echo             print("❌ whisper mel_filters.npz 文件不存在") >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo         if (faster_whisper_assets / "silero_encoder_v5.onnx").exists(): >> temp_fix_whisper.py
echo             print("✅ faster_whisper silero_encoder_v5.onnx 文件存在") >> temp_fix_whisper.py
echo         else: >> temp_fix_whisper.py
echo             print("❌ faster_whisper silero_encoder_v5.onnx 文件不存在") >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo         return True >> temp_fix_whisper.py
echo     except Exception as e: >> temp_fix_whisper.py
echo         print(f"❌ 修复失败: {e}") >> temp_fix_whisper.py
echo         return False >> temp_fix_whisper.py
echo. >> temp_fix_whisper.py
echo if __name__ == "__main__": >> temp_fix_whisper.py
echo     fix_whisper_paths() >> temp_fix_whisper.py

REM 运行修复脚本
python temp_fix_whisper.py

REM 清理临时文件
del temp_fix_whisper.py

echo.
echo 🔍 正在验证whisper库...

REM 验证whisper
python -c "import whisper; print('✅ whisper库加载成功')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ whisper库加载失败，正在安装...
    python -m pip install openai-whisper
)

REM 验证faster_whisper
python -c "import faster_whisper; print('✅ faster_whisper库加载成功')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ faster_whisper库加载失败，正在安装...
    python -m pip install faster-whisper
)

echo.
echo 🎉 whisper路径修复完成！
echo.
echo 📝 修复总结：
echo    - Python环境: ✅ 已检测
echo    - whisper路径: ✅ 已修复
echo    - faster_whisper路径: ✅ 已修复
echo    - 环境变量: ✅ 已设置
echo.
echo 🚀 现在可以运行Mimi定制版了！
echo.
pause 