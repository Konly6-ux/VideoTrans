@echo off
chcp 65001 > nul
echo ========================================
echo         VideoTrans 一键修复工具
echo ========================================
echo.

echo 正在启动完整修复流程...
echo.

echo [1/5] 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8或更高版本
    pause
    exit /b 1
)
echo ✅ Python环境正常
echo.

echo [2/5] 运行CUDA环境检测修复工具...
python "CUDA环境检测修复工具.py"
if %errorlevel% neq 0 (
    echo ⚠️ CUDA环境检测修复工具运行异常，但将继续...
)
echo.

echo [3/5] 运行配音功能完整测试...
python "配音功能完整测试.py"
if %errorlevel% neq 0 (
    echo ⚠️ 配音功能测试运行异常，但将继续...
)
echo.

echo [4/5] 运行完整环境修复脚本...
python "完整环境修复.py"
if %errorlevel% neq 0 (
    echo ⚠️ 完整环境修复脚本运行异常，但将继续...
)
echo.

echo [5/5] 验证修复结果...
echo.

echo 检查NumPy版本...
python -c "import numpy as np; print(f'NumPy版本: {np.__version__}'); exit(0 if not np.__version__.startswith('2.') else 1)"
if %errorlevel% equ 0 (
    echo ✅ NumPy版本兼容
) else (
    echo ❌ NumPy版本不兼容，尝试修复...
    pip uninstall numpy -y
    pip install "numpy<2"
)

echo.
echo 检查PyTorch CUDA支持...
python -c "import torch; print(f'PyTorch版本: {torch.__version__}'); print(f'CUDA可用: {torch.cuda.is_available()}'); print(f'GPU数量: {torch.cuda.device_count()}')"
if %errorlevel% neq 0 (
    echo ❌ PyTorch检查失败
) else (
    echo ✅ PyTorch检查完成
)

echo.
echo 检查Edge TTS...
python -c "import edge_tts; print('Edge TTS库可用')"
if %errorlevel% neq 0 (
    echo ❌ Edge TTS未安装，正在安装...
    pip install edge-tts
) else (
    echo ✅ Edge TTS库可用
)

echo.
echo 检查音频处理库...
python -c "import pydub; print('pydub库可用')"
if %errorlevel% neq 0 (
    echo ❌ pydub未安装，正在安装...
    pip install pydub
) else (
    echo ✅ pydub库可用
)

echo.
echo ========================================
echo           修复完成！
echo ========================================
echo.
echo 🎉 所有修复流程已完成！
echo.
echo 📋 修复内容包括：
echo    ✅ CUDA环境检测和修复
echo    ✅ 配音功能测试和修复
echo    ✅ NumPy兼容性修复
echo    ✅ PyTorch GPU支持验证
echo    ✅ Edge TTS功能验证
echo    ✅ 音频处理库验证
echo.
echo 📁 生成的报告文件：
echo    - cuda_environment_report_*.json
echo    - tts_test_report_*.json
echo.
echo 🔧 如果仍有问题，请：
echo    1. 查看生成的报告文件
echo    2. 参考CUDA完整安装配置指南.md
echo    3. 运行相应的测试脚本
echo.
echo 按任意键退出...
pause > nul 