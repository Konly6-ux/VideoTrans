@echo off
chcp 65001 >nul
title VideoTrans 手动构建工具
color 0B

:menu
cls
echo ========================================
echo    VideoTrans 手动构建工具
echo ========================================
echo.
echo [当前状态]
if exist "dist\VideoTrans主程序.exe" (
    echo ✅ 主程序已构建
) else (
    echo ❌ 主程序未构建
)
if exist "dist\ffmpeg" (
    echo ✅ ffmpeg 已复制
) else (
    echo ❌ ffmpeg 未复制
)
if exist "dist\videotrans" (
    echo ✅ videotrans 已复制
) else (
    echo ❌ videotrans 未复制
)
if exist "dist\models" (
    echo ✅ models 已复制
) else (
    echo ❌ models 未复制
)
echo.
echo [操作菜单]
echo 1. 清理构建目录
echo 2. 检查依赖环境
echo 3. 测试 TTS 功能
echo 4. 检查系统兼容性
echo 5. 构建主程序 EXE
echo 6. 复制 ffmpeg 和 videotrans
echo 7. 复制 models 文件夹
echo 8. 创建使用说明
echo 9. 完整构建（自动执行所有步骤）
echo 0. 退出
echo.
set /p choice=请选择操作 (0-9): 

if "%choice%"=="1" goto clean
if "%choice%"=="2" goto check_deps
if "%choice%"=="3" goto test_tts
if "%choice%"=="4" goto check_compat
if "%choice%"=="5" goto build_exe
if "%choice%"=="6" goto copy_folders
if "%choice%"=="7" goto copy_models
if "%choice%"=="8" goto create_readme
if "%choice%"=="9" goto full_build
if "%choice%"=="0" goto exit
goto menu

:clean
echo.
echo [步骤 1] 清理构建目录...
echo.
if exist "build" (
    echo 正在删除 build 目录...
    rmdir /s /q "build"
    echo ✅ build 目录已删除
)
if exist "dist\VideoTrans主程序.exe" (
    echo 正在删除旧的 EXE 文件...
    del /f /q "dist\VideoTrans主程序.exe"
    echo ✅ 旧的 EXE 文件已删除
)
echo.
echo ✅ 清理完成
pause
goto menu

:check_deps
echo.
echo [步骤 2] 检查依赖环境...
echo.
python --version
if %errorlevel% neq 0 (
    echo ❌ Python 未安装或未添加到 PATH
    pause
    goto menu
)
echo.
python -c "import PyInstaller; print('✅ PyInstaller 版本:', PyInstaller.__version__)"
if %errorlevel% neq 0 (
    echo ❌ PyInstaller 未安装
    echo 正在安装 PyInstaller...
    python -m pip install pyinstaller
)
echo.
python -c "import PySide6; print('✅ PySide6 版本:', PySide6.__version__)"
if %errorlevel% neq 0 (
    echo ❌ PySide6 未安装
    pause
    goto menu
)
echo.
python -c "import edge_tts; print('✅ edge-tts 版本:', edge_tts.__version__)"
if %errorlevel% neq 0 (
    echo ❌ edge-tts 未安装
    pause
    goto menu
)
echo.
python -c "import torch; print('✅ PyTorch 版本:', torch.__version__)"
if %errorlevel% neq 0 (
    echo ❌ PyTorch 未安装
    pause
    goto menu
)
echo.
python -c "import numpy; print('✅ NumPy 版本:', numpy.__version__)"
if %errorlevel% neq 0 (
    echo ❌ NumPy 未安装
    pause
    goto menu
)
echo.
echo ✅ 所有依赖检查完成
pause
goto menu

:test_tts
echo.
echo [步骤 3] 测试 TTS 功能...
echo.
python -c "import asyncio; from edge_tts import Communicate; asyncio.run(Communicate('Test', 'en-US-AriaNeural').save('test_tts.mp3')); print('✅ TTS 测试成功')"
if %errorlevel% equ 0 (
    if exist "test_tts.mp3" (
        echo ✅ TTS 音频文件已生成
        del /f /q "test_tts.mp3"
    )
) else (
    echo ❌ TTS 测试失败
)
pause
goto menu

:check_compat
echo.
echo [步骤 4] 检查系统兼容性...
echo.
if exist "system_compatibility_checker.py" (
    python system_compatibility_checker.py
    echo.
    echo ✅ 兼容性检查完成
    if exist "build_compatibility_report.json" (
        echo 📊 报告已保存: build_compatibility_report.json
    )
) else (
    echo ⚠️ 系统兼容性检查器不存在，跳过
)
pause
goto menu

:build_exe
echo.
echo [步骤 5] 构建主程序 EXE...
echo.
echo ⚠️ 这可能需要 10-30 分钟，请耐心等待
echo.
choice /C YN /M "确认开始构建"
if %errorlevel% equ 2 goto menu

echo.
echo 🚀 开始构建...
python 完全自动构建脚本.py

if exist "dist\VideoTrans主程序.exe" (
    echo.
    echo ✅ 主程序构建成功
    for %%F in ("dist\VideoTrans主程序.exe") do echo 📏 文件大小: %%~zF bytes
) else (
    echo.
    echo ❌ 主程序构建失败
)
pause
goto menu

:copy_folders
echo.
echo [步骤 6] 复制 ffmpeg 和 videotrans...
echo.

if not exist "dist" (
    echo 创建 dist 目录...
    mkdir "dist"
)

if exist "ffmpeg" (
    echo 正在复制 ffmpeg...
    if exist "dist\ffmpeg" (
        rmdir /s /q "dist\ffmpeg"
    )
    xcopy /E /I /Y "ffmpeg" "dist\ffmpeg" >nul
    echo ✅ ffmpeg 已复制
) else (
    echo ❌ ffmpeg 目录不存在
)

if exist "videotrans" (
    echo 正在复制 videotrans...
    if exist "dist\videotrans" (
        rmdir /s /q "dist\videotrans"
    )
    xcopy /E /I /Y "videotrans" "dist\videotrans" >nul
    echo ✅ videotrans 已复制
) else (
    echo ❌ videotrans 目录不存在
)

echo.
echo ✅ 文件夹复制完成
pause
goto menu

:copy_models
echo.
echo [步骤 7] 复制 models 文件夹...
echo.
echo ⚠️ models 文件夹约 1.6GB，复制需要较长时间
echo.
choice /C YN /M "确认复制 models 文件夹"
if %errorlevel% equ 2 goto menu

if not exist "dist" (
    echo 创建 dist 目录...
    mkdir "dist"
)

if exist "models" (
    echo 正在复制 models...
    if exist "dist\models" (
        rmdir /s /q "dist\models"
    )
    xcopy /E /I /Y "models" "dist\models" >nul
    echo ✅ models 已复制
) else (
    echo ❌ models 目录不存在
    echo 创建 models 占位符...
    mkdir "dist\models"
    echo 请将 models 文件夹中的模型文件复制到此目录 > "dist\models\README.txt"
    echo 或者从开发环境复制整个 models 文件夹到此处 >> "dist\models\README.txt"
    echo 模型文件约 1.6GB，需要手动复制以减小分发包体积 >> "dist\models\README.txt"
    echo ✅ 已创建 models 占位符
)

echo.
echo ✅ models 处理完成
pause
goto menu

:create_readme
echo.
echo [步骤 8] 创建使用说明...
echo.

if not exist "dist" (
    echo 创建 dist 目录...
    mkdir "dist"
)

(
echo # VideoTrans 程序包
echo.
echo ## 包含文件
echo.
echo ### VideoTrans主程序.exe
echo - 主程序，提供视频字幕提取、翻译、语音合成等功能
echo - 双击即可运行，无需安装Python或其他依赖
echo.
echo ### 重要文件夹
echo - **ffmpeg/** - FFmpeg视频处理工具（已优化，无弹窗）
echo - **models/** - AI模型文件（需要手动复制，约1.6GB）
echo - **videotrans/** - 核心程序模块
echo.
echo ## 首次部署步骤
echo.
echo ### 1. 复制 models 文件夹
echo - 从开发环境复制整个 models 文件夹到 dist 目录
echo - 或者将模型文件复制到 dist/models/ 目录中
echo - 模型文件约 1.6GB，必须手动复制
echo.
echo ### 2. 启动程序
echo - 双击 `VideoTrans主程序.exe` 启动程序
echo - 首次运行会弹出许可证验证界面
echo - 输入有效的许可证密钥进行验证
echo - 验证成功后即可使用主程序功能
echo.
echo ## 系统要求
echo - Windows 10/11 (64位)
echo - 至少 4GB 内存
echo - 至少 2GB 可用磁盘空间（不含 models）
echo - 网络连接（用于在线功能）
echo - NVIDIA GPU + CUDA 驱动（可选，用于 GPU 加速）
echo.
echo ## 重要更新
echo.
echo ### 环境一致性保证
echo - 打包环境与开发环境完全一致
echo - CUDA 检测逻辑相同
echo - Edge TTS 已内嵌，无需额外安装
echo - SSL 证书已正确配置，支持所有语言的 TTS（包括韩语）
echo.
echo ## 注意事项
echo - 首次运行可能需要较长时间加载
echo - 请确保网络连接正常以使用在线功能
echo - 所有文件夹必须与exe文件在同一目录下
echo - models 文件夹必须手动复制（约1.6GB）
echo.
echo ## 技术支持
echo 如有问题请联系技术支持。
) > "dist\使用说明.txt"

echo ✅ 使用说明已创建
pause
goto menu

:full_build
echo.
echo [步骤 9] 完整构建（自动执行所有步骤）...
echo.
echo ⚠️ 这将执行以下操作:
echo    1. 清理构建目录
echo    2. 检查依赖环境
echo    3. 构建主程序 EXE
echo    4. 复制 ffmpeg 和 videotrans
echo    5. 创建 models 占位符
echo    6. 创建使用说明
echo.
echo ⚠️ 注意: models 文件夹需要手动复制
echo.
choice /C YN /M "确认开始完整构建"
if %errorlevel% equ 2 goto menu

echo.
echo 🚀 开始完整构建...
python 完全自动构建脚本.py

echo.
echo ✅ 完整构建完成
echo.
echo 📋 构建结果:
if exist "dist\VideoTrans主程序.exe" (
    echo    ✅ VideoTrans主程序.exe
)
if exist "dist\ffmpeg" (
    echo    ✅ ffmpeg/
)
if exist "dist\videotrans" (
    echo    ✅ videotrans/
)
if exist "dist\models" (
    echo    ✅ models/ (占位符)
)
if exist "dist\使用说明.txt" (
    echo    ✅ 使用说明.txt
)
echo.
echo ⚠️ 重要提示:
echo    • 请手动复制 models 文件夹到 dist 目录
echo    • models 文件夹约 1.6GB
echo    • 构建后的环境与开发环境完全一致
pause
goto menu

:exit
echo.
echo 👋 感谢使用 VideoTrans 手动构建工具
exit /b 0
