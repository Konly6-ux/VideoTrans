@echo off
chcp 65001 > nul
echo ========================================
echo VideoTrans 一键修复所有问题
echo ========================================
echo.

echo [1/5] 检查Python环境...
python --version
if errorlevel 1 (
    echo ❌ Python未安装或不在PATH中
    pause
    exit /b 1
)
echo ✅ Python环境正常
echo.

echo [2/5] 运行CUDA环境检测...
python cuda_detection_tool.py
if errorlevel 1 (
    echo ❌ CUDA检测失败
    pause
    exit /b 1
)
echo ✅ CUDA检测完成
echo.

echo [3/5] 修复NumPy兼容性...
python -c "import numpy; print('NumPy版本:', numpy.__version__)"
if errorlevel 1 (
    echo 安装NumPy...
    pip install numpy==1.24.3
)
echo ✅ NumPy兼容性检查完成
echo.

echo [4/5] 安装缺失的依赖...
echo 安装音频处理库...
pip install pydub edge_tts aiohttp soundfile librosa
echo ✅ 依赖安装完成
echo.

echo [5/5] 测试TTS功能...
python -c "
import asyncio
import edge_tts
async def test():
    try:
        communicate = edge_tts.Communicate('Hello World', 'en-US-AriaNeural')
        await communicate.save('test_tts.wav')
        import os
        if os.path.exists('test_tts.wav'):
            os.remove('test_tts.wav')
        print('✅ TTS功能正常')
    except Exception as e:
        print(f'❌ TTS功能异常: {e}')

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)
try:
    loop.run_until_complete(test())
finally:
    loop.close()
"
echo ✅ TTS功能测试完成
echo.

echo ========================================
echo 修复完成！
echo ========================================
echo.
echo 如果仍有问题，请查看生成的报告文件
echo 或运行 python cuda_detection_tool.py 进行详细检测
echo.
pause 