@echo off
chcp 65001 >nul

REM 自动安装VideoTrans所需依赖

set PACKAGES=requests numpy PySide6 pydub soundfile opencv-python urllib3 faster-whisper zhconv torch numba openai-whisper edge-tts gtts

REM 升级pip
python -m pip install --upgrade pip

REM 依次安装所有依赖
for %%i in (%PACKAGES%) do (
    echo 正在安装 %%i ...
    python -m pip install %%i
)

echo.
echo 所有依赖安装完成！如有失败项请手动 pip install 包名
pause 