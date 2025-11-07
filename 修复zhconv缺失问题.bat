@echo off
chcp 65001 >nul
echo ========================================
echo    修复 zhconv 模块缺失问题
echo ========================================
echo.

color 0B

echo [信息] zhconv 是中文简繁转换库，用于处理中文字幕
echo [信息] 正在安装 zhconv...
echo.

.venv\Scripts\python.exe -m pip install zhconv==1.4.3

if %errorlevel% equ 0 (
    echo.
    echo [✓] zhconv 安装成功！
    echo.
    echo [测试] 正在测试 zhconv 导入...
    .venv\Scripts\python.exe -c "import zhconv; print('[✓] zhconv 导入测试成功'); print(f'[信息] zhconv 版本: {zhconv.__version__}')"
    
    if %errorlevel% equ 0 (
        echo.
        echo ========================================
        echo 修复完成！现在可以正常使用程序了
        echo ========================================
    ) else (
        echo.
        echo [!] 警告: zhconv 导入测试失败
        echo [建议] 请手动运行: pip install zhconv
    )
) else (
    echo.
    echo [✗] zhconv 安装失败
    echo.
    echo [建议] 请尝试以下方法:
    echo 1. 检查网络连接
    echo 2. 手动运行: .venv\Scripts\pip.exe install zhconv
    echo 3. 使用国内镜像: .venv\Scripts\pip.exe install zhconv -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo.
pause
