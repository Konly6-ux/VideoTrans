@echo off
chcp 65001 >nul
echo ========================================
echo    检查并安装所有缺失依赖
echo ========================================
echo.

color 0E

:: 定义关键依赖列表
set "DEPS=zhconv websockets requests numpy PySide6 pydub soundfile opencv-python faster-whisper torch"

echo [1/3] 检查已安装的依赖...
echo.

for %%d in (%DEPS%) do (
    echo 检查 %%d...
    .venv\Scripts\python.exe -c "import %%d" 2>nul
    if errorlevel 1 (
        echo [!] %%d 未安装
        set "MISSING=!MISSING! %%d"
    ) else (
        echo [✓] %%d 已安装
    )
)

echo.
echo [2/3] 安装缺失的依赖...
echo.

:: 安装 zhconv
.venv\Scripts\python.exe -c "import zhconv" 2>nul
if errorlevel 1 (
    echo [安装] zhconv (中文简繁转换)...
    .venv\Scripts\pip.exe install zhconv==1.4.3
    if errorlevel 1 (
        echo [!] zhconv 安装失败，尝试使用国内镜像...
        .venv\Scripts\pip.exe install zhconv==1.4.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
    )
)

:: 安装 websockets
.venv\Scripts\python.exe -c "import websockets" 2>nul
if errorlevel 1 (
    echo [安装] websockets (WebSocket通信)...
    .venv\Scripts\pip.exe install websockets
)

:: 安装 requests
.venv\Scripts\python.exe -c "import requests" 2>nul
if errorlevel 1 (
    echo [安装] requests (HTTP库)...
    .venv\Scripts\pip.exe install requests
)

:: 安装 numpy
.venv\Scripts\python.exe -c "import numpy" 2>nul
if errorlevel 1 (
    echo [安装] numpy (数值计算)...
    .venv\Scripts\pip.exe install numpy
)

:: 安装 PySide6
.venv\Scripts\python.exe -c "import PySide6" 2>nul
if errorlevel 1 (
    echo [安装] PySide6 (GUI框架)...
    .venv\Scripts\pip.exe install PySide6
)

:: 安装 pydub
.venv\Scripts\python.exe -c "import pydub" 2>nul
if errorlevel 1 (
    echo [安装] pydub (音频处理)...
    .venv\Scripts\pip.exe install pydub
)

:: 安装 soundfile
.venv\Scripts\python.exe -c "import soundfile" 2>nul
if errorlevel 1 (
    echo [安装] soundfile (音频文件处理)...
    .venv\Scripts\pip.exe install soundfile
)

:: 安装 opencv-python
.venv\Scripts\python.exe -c "import cv2" 2>nul
if errorlevel 1 (
    echo [安装] opencv-python (视频处理)...
    .venv\Scripts\pip.exe install opencv-python
)

echo.
echo [3/3] 验证安装结果...
echo.

:: 验证关键依赖
.venv\Scripts\python.exe -c "import zhconv; import websockets; import requests; import numpy; import PySide6; print('[✓] 所有关键依赖验证通过')"

if errorlevel 1 (
    echo [!] 部分依赖验证失败
    echo [建议] 请查看上面的错误信息
) else (
    echo.
    echo ========================================
    echo 所有依赖安装完成！
    echo ========================================
    echo.
    echo 现在可以正常运行程序了
)

echo.
pause
