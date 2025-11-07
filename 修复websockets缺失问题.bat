@echo off
chcp 65001 >nul
echo ========================================
echo    修复 websockets 模块缺失问题
echo ========================================
echo.

color 0D

echo [信息] websockets 是 WebSocket 通信库
echo [用途] Edge TTS 语音合成功能需要
echo [信息] 正在安装 websockets...
echo.

.venv\Scripts\python.exe -m pip install websockets

if %errorlevel% equ 0 (
    echo.
    echo [✓] websockets 安装成功！
    echo.
    echo [测试] 正在测试 websockets 导入...
    .venv\Scripts\python.exe -c "import websockets; print('[✓] websockets 导入测试成功'); print(f'[信息] websockets 版本: {websockets.__version__}')"
    
    if %errorlevel% equ 0 (
        echo.
        echo ========================================
        echo 修复完成！现在可以使用 Edge TTS 了
        echo ========================================
    ) else (
        echo.
        echo [!] 警告: websockets 导入测试失败
        echo [建议] 请手动运行: pip install websockets
    )
) else (
    echo.
    echo [✗] websockets 安装失败
    echo.
    echo [建议] 请尝试以下方法:
    echo 1. 检查网络连接
    echo 2. 手动运行: .venv\Scripts\pip.exe install websockets
    echo 3. 使用国内镜像: .venv\Scripts\pip.exe install websockets -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo.
pause
