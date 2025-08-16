@echo off
chcp 65001 >nul
echo ========================================
echo    Mimi定制版1.0 安装程序生成器
echo ========================================
echo.

echo [SEARCH] 检查Inno Setup编译器...
where iscc >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] 未找到Inno Setup编译器 (iscc.exe)
    echo.
    echo [DOWNLOAD] 请下载并安装Inno Setup:
    echo     https://jrsoftware.org/isdl.php
    echo.
    echo [TIP] 安装后请确保iscc.exe在系统PATH中
    echo.
    pause
    exit /b 1
)

echo [OK] Inno Setup编译器已找到
echo.

echo [SEARCH] 检查必要文件...
if not exist "dist\sp.exe" (
    echo [ERROR] 未找到主程序文件: dist\sp.exe
    echo [TIP] 请先运行PyInstaller打包程序
    pause
    exit /b 1
)

if not exist "videotrans\styles\icon.ico" (
    echo [ERROR] 未找到图标文件: videotrans\styles\icon.ico
    pause
    exit /b 1
)

if not exist "videotrans\styles\logo.png" (
    echo [ERROR] 未找到Logo文件: videotrans\styles\logo.png
    pause
    exit /b 1
)

if not exist "LICENSE.txt" (
    echo [ERROR] 未找到许可证文件: LICENSE.txt
    pause
    exit /b 1
)

echo [OK] 所有必要文件已找到
echo.

echo 📁 创建安装程序输出目录...
if not exist "installer" mkdir installer
echo [OK] 输出目录已创建
echo.

echo 🔨 开始编译安装程序...
echo [NOTE] 使用脚本: installer_script.iss
echo [PACKAGE] 输出目录: installer\
echo.

iscc installer_script.iss

if %errorlevel% equ 0 (
    echo.
    echo [OK] 安装程序编译成功！
    echo.
    echo [PACKAGE] 安装程序位置: installer\Mimi定制版1.0安装程序.exe
    echo.
    echo [SUCCESS] 您现在可以分发这个安装程序了
    echo.
    
    echo [STATS] 文件信息:
    if exist "installer\Mimi定制版1.0安装程序.exe" (
        for %%A in ("installer\Mimi定制版1.0安装程序.exe") do (
            echo    文件名: %%~nxA
            echo    大小: %%~zA 字节
            echo    修改时间: %%~tA
        )
    )
    
    echo.
    echo [TIP] 提示:
    echo    - 安装程序包含所有必要的依赖
    echo    - 用户无需安装Python环境
    echo    - 支持Windows 7及以上版本
    echo    - 自动创建开始菜单和桌面快捷方式
    echo.
) else (
    echo.
    echo [ERROR] 安装程序编译失败！
    echo [TIP] 请检查错误信息并修复问题
    echo.
)

pause 