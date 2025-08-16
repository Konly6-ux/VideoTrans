@echo off
chcp 936 >nul 2>&1
setlocal enabledelayedexpansion

echo ========================================
echo VideoTrans 环境依赖自动安装脚本
echo ========================================
echo.

echo [INFO] 开始检查和安装环境依赖...
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] 此脚本需要管理员权限运行！
    echo [INFO] 请右键点击此脚本，选择"以管理员身份运行"
    pause
    exit /b 1
)

:: 创建临时目录
set TEMP_DIR=%~dp0temp_install
if not exist "%TEMP_DIR%" mkdir "%TEMP_DIR%"

echo [STEP 1/4] 检查Python 3.11安装状态...
echo.

:: 检查Python是否已安装
python --version >nul 2>&1
if %errorLevel% equ 0 (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo [INFO] 检测到Python版本: !PYTHON_VERSION!
    
    :: 检查是否为3.11版本
    echo !PYTHON_VERSION! | findstr "3.11" >nul
    if !errorLevel! equ 0 (
        echo [OK] Python 3.11已安装
        goto :check_pip
    ) else (
        echo [WARN] 当前Python版本不是3.11，建议安装Python 3.11
        set /p INSTALL_PYTHON="是否要安装Python 3.11? (y/n): "
        if /i "!INSTALL_PYTHON!"=="y" goto :install_python
        if /i "!INSTALL_PYTHON!"=="yes" goto :install_python
        goto :check_pip
    )
) else (
    echo [INFO] 未检测到Python，开始安装Python 3.11...
    goto :install_python
)

:install_python
echo.
echo [STEP 2/4] 下载并安装Python 3.11...
echo.

set PYTHON_URL=https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe
set PYTHON_INSTALLER=%TEMP_DIR%\python-3.11.9-amd64.exe

echo [INFO] 正在下载Python 3.11.9...
echo [URL] %PYTHON_URL%

:: 使用PowerShell下载Python安装包
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PYTHON_URL%' -OutFile '%PYTHON_INSTALLER%'}"

if not exist "%PYTHON_INSTALLER%" (
    echo [ERROR] Python下载失败！
    echo [INFO] 请手动下载Python 3.11.9并安装
    echo [URL] %PYTHON_URL%
    pause
    exit /b 1
)

echo [INFO] 正在安装Python 3.11.9...
echo [INFO] 安装选项: 添加到PATH, 安装pip, 安装所有用户

:: 静默安装Python
"%PYTHON_INSTALLER%" /quiet InstallAllUsers=1 PrependPath=1 Include_test=0 Include_pip=1 Include_tcltk=1

if %errorLevel% neq 0 (
    echo [ERROR] Python安装失败！
    pause
    exit /b 1
)

echo [OK] Python 3.11.9安装完成
echo.

:: 刷新环境变量
echo [INFO] 刷新环境变量...
refreshenv >nul 2>&1

:: 等待安装完成
timeout /t 3 /nobreak >nul

:check_pip
echo.
echo [STEP 3/4] 检查pip并升级...
echo.

:: 检查pip是否可用
python -m pip --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] pip不可用，请检查Python安装
    pause
    exit /b 1
)

echo [INFO] 升级pip到最新版本...
python -m pip install --upgrade pip

echo [INFO] 配置pip使用国内镜像源...
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

echo [OK] pip配置完成
echo.

echo [STEP 4/4] 安装Python依赖库...
echo.

echo [INFO] 开始安装依赖库，这可能需要几分钟时间...
echo.

:: 优先从requirements.txt安装
if exist "requirements.txt" (
    echo [INFO] 从requirements.txt安装依赖...
    python -m pip install -r requirements.txt
    if %errorLevel% equ 0 (
        echo [OK] 所有依赖从requirements.txt安装完成
        goto :verify_installation
    ) else (
        echo [WARN] requirements.txt安装失败，尝试单独安装
    )
)

:: 单独安装关键库
echo [INFO] 安装GUI框架...
python -m pip install PySide6==6.5.2
if %errorLevel% neq 0 (
    echo [ERROR] PySide6安装失败
    goto :install_error
)
echo [OK] PySide6安装完成

echo [INFO] 安装深度学习框架 (GPU版本)...
python -m pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
if %errorLevel% neq 0 (
    echo [ERROR] PyTorch安装失败
    goto :install_error
)
echo [OK] PyTorch安装完成

echo [INFO] 安装语音识别库...
python -m pip install openai-whisper==20231117
if %errorLevel% neq 0 (
    echo [ERROR] Whisper安装失败
    goto :install_error
)
echo [OK] Whisper安装完成

echo [INFO] 安装音频视频处理库...
python -m pip install pydub==0.25.1 soundfile==0.12.1 librosa==0.10.1 moviepy==1.0.3
if %errorLevel% neq 0 (
    echo [ERROR] 音频视频处理库安装失败
    goto :install_error
)
echo [OK] 音频视频处理库安装完成

echo [INFO] 安装图像处理库...
python -m pip install opencv-python==4.8.1.78 Pillow==10.0.1
if %errorLevel% neq 0 (
    echo [ERROR] OpenCV安装失败
    goto :install_error
)
echo [OK] 图像处理库安装完成

echo [INFO] 安装数据处理库...
python -m pip install numpy==1.24.3 pandas==2.0.3
if %errorLevel% neq 0 (
    echo [ERROR] 数据处理库安装失败
    goto :install_error
)
echo [OK] 数据处理库安装完成

echo [INFO] 安装网络和工具库...
python -m pip install requests==2.31.0 aiohttp==3.8.5 websockets==11.0.3
if %errorLevel% neq 0 (
    echo [ERROR] 网络库安装失败
    goto :install_error
)
echo [OK] 网络库安装完成

echo [INFO] 安装语音合成库...
python -m pip install edge-tts==6.1.7 gtts==2.3.2
if %errorLevel% neq 0 (
    echo [ERROR] 语音合成库安装失败
    goto :install_error
)
echo [OK] 语音合成库安装完成

echo [INFO] 安装翻译库...
python -m pip install googletrans==4.0.0rc1 deep-translator==1.11.4
if %errorLevel% neq 0 (
    echo [ERROR] 翻译库安装失败
    goto :install_error
)
echo [OK] 翻译库安装完成

echo [INFO] 安装文本处理库...
python -m pip install zhconv==1.4.3 jieba==0.42.1
if %errorLevel% neq 0 (
    echo [ERROR] 文本处理库安装失败
    goto :install_error
)
echo [OK] 文本处理库安装完成

echo [INFO] 安装配置文件处理库...
python -m pip install configparser==6.0.0 pyyaml==6.0.1
if %errorLevel% neq 0 (
    echo [ERROR] 配置文件库安装失败
    goto :install_error
)
echo [OK] 配置文件库安装完成

echo [INFO] 安装加密库...
python -m pip install cryptography==41.0.4
if %errorLevel% neq 0 (
    echo [ERROR] 加密库安装失败
    goto :install_error
)
echo [OK] 加密库安装完成

echo [INFO] 安装工具库...
python -m pip install tqdm==4.66.1 psutil==5.9.5 chardet==5.2.0
if %errorLevel% neq 0 (
    echo [ERROR] 工具库安装失败
    goto :install_error
)
echo [OK] 工具库安装完成

:verify_installation
echo.
echo ========================================
echo [SUCCESS] 所有依赖库安装完成！
echo ========================================
echo.

echo [INFO] 验证安装结果...
echo.

:: 验证关键库
echo [TEST] 验证PySide6...
python -c "import PySide6; print('PySide6: OK')" 2>nul
if %errorLevel% neq 0 echo [WARN] PySide6验证失败

echo [TEST] 验证PyTorch...
python -c "import torch; print('PyTorch: OK')" 2>nul
if %errorLevel% neq 0 echo [WARN] PyTorch验证失败

echo [TEST] 验证Whisper...
python -c "import whisper; print('Whisper: OK')" 2>nul
if %errorLevel% neq 0 echo [WARN] Whisper验证失败

echo [TEST] 验证OpenCV...
python -c "import cv2; print('OpenCV: OK')" 2>nul
if %errorLevel% neq 0 echo [WARN] OpenCV验证失败

echo.
echo [INFO] 清理临时文件...
if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"

echo.
echo ========================================
echo [COMPLETE] 环境依赖安装完成！
echo ========================================
echo.
echo [INFO] 现在您可以运行VideoTrans主程序了
echo [INFO] 双击"启动主程序.bat"开始使用
echo.
pause
exit /b 0

:install_error
echo.
echo [ERROR] 依赖库安装过程中出现错误！
echo [INFO] 您可以手动运行以下命令重试:
echo.
echo pip install -r requirements.txt
echo.
echo [INFO] 或者分别安装失败的库
echo.
pause
exit /b 1