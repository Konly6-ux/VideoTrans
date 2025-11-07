@echo off
chcp 65001 >nul
echo ========================================
echo    修复 FFprobe 缺失问题
echo ========================================
echo.

color 0C

echo [问题] FFprobe.exe 不存在，导致视频分析失败
echo [位置] 应该在: D:\1\ffmpeg\ffprobe.exe
echo.

:: 检查ffmpeg.exe是否存在
if exist "ffmpeg\ffmpeg.exe" (
    echo [✓] 找到 ffmpeg.exe
) else (
    echo [✗] ffmpeg.exe 也不存在
    echo [错误] 请先确保 ffmpeg.exe 存在
    pause
    exit /b 1
)

echo.
echo [解决方案] 有以下几种方法:
echo.
echo 1. 从官方下载完整的FFmpeg包（推荐）
echo 2. 从备份目录复制
echo 3. 使用在线下载脚本
echo.

set /p choice="请选择方法 (1/2/3): "

if "%choice%"=="1" goto download_official
if "%choice%"=="2" goto copy_backup
if "%choice%"=="3" goto download_script
goto invalid_choice

:download_official
echo.
echo ========================================
echo 方法1: 从官方下载
echo ========================================
echo.
echo [信息] 正在打开FFmpeg官方下载页面...
echo [网址] https://www.gyan.dev/ffmpeg/builds/
echo.
echo 请下载 "ffmpeg-release-essentials.zip"
echo 解压后将 ffprobe.exe 复制到: D:\1\ffmpeg\
echo.
start https://www.gyan.dev/ffmpeg/builds/
echo.
echo 下载完成后，请将 ffprobe.exe 放到 ffmpeg 目录
pause
goto end

:copy_backup
echo.
echo ========================================
echo 方法2: 从备份复制
echo ========================================
echo.

:: 检查可能的备份位置
set "found=0"

if exist "ffmpeg\ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe" (
    echo [✓] 找到备份: ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe
    copy "ffmpeg\ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe" "ffmpeg\ffprobe.exe"
    set "found=1"
)

if exist "backup\ffprobe.exe" (
    echo [✓] 找到备份: backup\ffprobe.exe
    copy "backup\ffprobe.exe" "ffmpeg\ffprobe.exe"
    set "found=1"
)

if "%found%"=="0" (
    echo [✗] 未找到备份文件
    echo [建议] 请使用方法1或方法3
    pause
    exit /b 1
)

echo [✓] 复制完成
goto verify

:download_script
echo.
echo ========================================
echo 方法3: 使用下载脚本
echo ========================================
echo.
echo [信息] 正在下载 ffprobe.exe...
echo.

:: 使用PowerShell下载
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $url = 'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip'; $output = 'ffmpeg_temp.zip'; Write-Host '[下载] 正在下载FFmpeg完整包...'; try { Invoke-WebRequest -Uri $url -OutFile $output -UseBasicParsing; Write-Host '[✓] 下载完成'; } catch { Write-Host '[✗] 下载失败:' $_.Exception.Message; exit 1; }}"

if %errorlevel% neq 0 (
    echo [✗] 下载失败
    echo [建议] 请使用方法1手动下载
    pause
    exit /b 1
)

echo [信息] 正在解压...
powershell -Command "Expand-Archive -Path 'ffmpeg_temp.zip' -DestinationPath 'ffmpeg_temp' -Force"

:: 查找并复制ffprobe.exe
for /r "ffmpeg_temp" %%f in (ffprobe.exe) do (
    echo [✓] 找到 ffprobe.exe: %%f
    copy "%%f" "ffmpeg\ffprobe.exe"
    goto cleanup
)

:cleanup
echo [信息] 清理临时文件...
rd /s /q "ffmpeg_temp" 2>nul
del "ffmpeg_temp.zip" 2>nul
goto verify

:verify
echo.
echo ========================================
echo 验证安装
echo ========================================
echo.

if exist "ffmpeg\ffprobe.exe" (
    echo [✓] ffprobe.exe 已存在
    
    :: 测试ffprobe
    echo [测试] 正在测试 ffprobe...
    ffmpeg\ffprobe.exe -version >nul 2>&1
    
    if %errorlevel% equ 0 (
        echo [✓] ffprobe 工作正常
        echo.
        echo ========================================
        echo 修复完成！
        echo ========================================
        echo.
        echo 现在可以正常使用程序了
    ) else (
        echo [!] ffprobe 可能无法正常工作
        echo [建议] 请重新下载
    )
) else (
    echo [✗] ffprobe.exe 仍然不存在
    echo [建议] 请手动下载并放置到 ffmpeg 目录
)

goto end

:invalid_choice
echo [✗] 无效的选择
pause
exit /b 1

:end
echo.
pause
